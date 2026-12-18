"""Optional material intake, corrections, display, retention and publication."""
import copy
import csv
import io
import json
import unittest

import build
import test_agent_register as agent
import test_drive_gallery_editing as phone
import test_operations_v2 as ops
from test_photo_links import PreviewHarness
from register_ops import RegisterError, verify_material_description
from listing_material import listing_material
from visual_register import render


class MaterialPhoneChecks(unittest.TestCase):
    fixture = phone.PhoneGalleryEditing.fixture
    client_tree = phone.PhoneGalleryEditing.client_tree
    folder = phone.PhoneGalleryEditing.folder
    put = phone.PhoneGalleryEditing.put
    file = phone.PhoneGalleryEditing.file

    def setUp(self):
        self.client_tree()

    def set_material(self, value):
        self.row['material'] = value
        next(x for x in self.folder('register/NEW') if x['name'] == 'pbs-sar-001.json')['data']['material'] = value

    def test_intake_blank_and_supplied_material_reach_row_submission_confirmation_and_caption(self):
        for value in ['', 'Silk-cotton blend, 70% cotton / 30% silk', 'Cotton "silk" \\ finish']:
            with self.subTest(value=value):
                tree = ops.PhoneFlowChecks.complete_tree(None, [
                    {'name':'settings.json','data':{'rootId':build.ROOT_ID,'schemaVersion':2,'mode':'active','minimumShortcutBuild':22,
                                                  'newProductCategories':{'SAR':'enabled'}}},
                    {'name':'sku-start.json','data':{'SAR':0}}])
                h = PreviewHarness(tree, {'answers':['1','100','200','500',value],
                     'photoSelections':[[{'name':'one','extension':'jpeg'}]]},
                     menu_choices=['Saree (SAR)','Save this product and gallery','Finish for now'])
                h.run(build.new_product({'filename':'test'}))
                for path in ['register/NEW/pbs-sar-001.json','products/pbs-sar-001.json']:
                    self.assertEqual(self.file(h,path)['data']['material'],value)
                self.assertTrue(any('Fabric / material: '+(value or 'Not provided') in p for p in h.menu_prompts))
                self.assertIn('FABRIC / MATERIAL: '+(value or 'Not provided'),h.clipboard)

    def test_row_rewrites_preserve_free_text_and_accept_missing_legacy_material(self):
        for value in [None, 'Silk "cotton" \\ blend\nwith trim\t& metal']:
            row=copy.deepcopy(self.row)
            if value is not None:row['material']=value
            s=build.Store('Writer',{'filename':'test'},build.BLUE)
            fields=s.row_fields(build.named('row'))
            s.save_row('NEW','pbs-sar-001',{**fields,'sellingPrice':'999'})
            h=PreviewHarness([],{'row':{'data':row}});h.run(s)
            saved=json.loads(h.saves[-1][1])
            self.assertEqual(saved['material'],value or '')
            self.assertEqual(saved['sellingPrice'],999)

    def test_client_can_correct_and_clear_new_material_with_valid_json_audit(self):
        self.set_material('Cotton')
        for value in ['Silk "cotton" \\ blend','']:
            h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1',value]},
                  menu_choices=['Saree (SAR)','Correct fabric / material','Save material'])
            h.run(build.fix_product({'filename':'test'}))
            saved=self.file(h,'register/NEW/pbs-sar-001.json')['data']
            self.assertEqual(saved['material'],value)
            self.assertEqual(saved['sellingPrice'],self.row['sellingPrice'])
            logs=[json.loads(data) for path,data in h.saves if path.startswith('log/')]
            self.assertEqual(logs[-1]['newValue'],value)
            self.assertEqual(logs[-1]['eventType'],'MATERIAL_CORRECTED')

    def test_cancelled_material_correction_has_no_writes(self):
        for status in ['NEW','IN_PROGRESS','READY_TO_PUBLISH','LIVE']:
            with self.subTest(status=status):
                self.client_tree()
                current=self.folder('register/NEW').pop()
                current['data']['productStatus']=status
                self.folder('register/'+status).append(current)
                h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1','Cotton']},
                      menu_choices=['Saree (SAR)','Correct fabric / material','Cancel'])
                before=copy.deepcopy(h.root)
                h.run(build.fix_product({'filename':'test'}))
                self.assertNotIn('Already being listed',h.alerts)
                self.assertEqual(h.saves,[])
                self.assertEqual(h.root,before)

    def test_operator_can_still_correct_live_material(self):
        self.set_material('Cotton')
        current=self.folder('register/NEW').pop()
        current['data']['productStatus']='LIVE'
        self.folder('register/LIVE').append(current)
        h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1','Silk-cotton blend']},
              menu_choices=['Correct fabric / material','Saree (SAR)','Save material'])
        h.run(build.work_on_product({'filename':'test'}))
        saved=self.file(h,'register/LIVE/pbs-sar-001.json')['data']
        self.assertEqual(saved['material'],'Silk-cotton blend')
        self.assertEqual(saved['productStatus'],'LIVE')

    def test_client_can_correct_material_at_every_started_status_preserving_other_fields(self):
        for status in ['IN_PROGRESS','READY_TO_PUBLISH','LIVE']:
            with self.subTest(status=status):
                self.client_tree()
                current=self.folder('register/NEW').pop()
                current['data']['productStatus']=status
                current['data']['material']='Cotton'
                current['data']['shopifyUrl']='https://example.com/products/saree'
                before=copy.deepcopy(current['data'])
                self.folder('register/'+status).append(current)
                h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1','Silk-cotton blend']},
                      menu_choices=['Saree (SAR)','Correct fabric / material','Save material'])
                h.run(build.fix_product({'filename':'test'}))
                self.assertNotIn('Already being listed',h.alerts)
                self.assertEqual(self.file(h,'register/'+status+'/pbs-sar-001.json')['data'],
                                 {**before,'material':'Silk-cotton blend'})
                self.assertEqual(self.file(h,'products/pbs-sar-001.json')['data'],
                                 self.file(PreviewHarness(self.tree),'products/pbs-sar-001.json')['data'])
                logs=[json.loads(data) for path,data in h.saves if path.startswith('log/')]
                self.assertEqual(logs[-1]['source'],'client')
                self.assertEqual(logs[-1]['previousValue'],'Cotton')
                self.assertIn('Shopify',logs[-1]['notes'])
                self.assertIn('does not change Shopify',h.alert_details[-1]['message'])

    def test_material_save_rereads_current_row_after_confirmation_for_both_roles(self):
        for actor, maker, choices in [
            ('client',build.fix_product,['Saree (SAR)','Correct fabric / material','Save material']),
            ('operator',build.work_on_product,['Correct fabric / material','Saree (SAR)','Save material']),
        ]:
            with self.subTest(actor=actor):
                self.client_tree()
                h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1','Linen']},menu_choices=choices)
                latest={**self.row,'material':'Cotton','stockStatus':'OUT_OF_STOCK','costPrice':150,
                        'sellingPrice':300,'productStatus':'LIVE','publishedAt':'now',
                        'lastStockUpdateAt':'later','shopifyUrl':'https://example.com/products/saree',
                        'weightGrams':600,'weightSource':'measured','operatorNotes':'updated'}
                def concurrent_update(params):
                    if 'Save material' in params.get('WFMenuItems',[]):
                        node=self.file(h,'register/NEW/pbs-sar-001.json')
                        self.file(h,'register/NEW')['children'].remove(node)
                        node['data']=copy.deepcopy(latest)
                        self.file(h,'register/LIVE')['children'].append(node)
                h.before_menu=concurrent_update
                h.run(maker({'filename':'test'}))
                self.assertEqual(self.file(h,'register/LIVE/pbs-sar-001.json')['data'],{**latest,'material':'Linen'})
                self.assertEqual(self.file(h,'register/NEW')['children'],[])
                logs=[json.loads(data) for path,data in h.saves if path.startswith('log/')]
                self.assertEqual(logs[-1]['previousValue'],'Cotton')
                self.assertEqual(logs[-1]['source'],actor)

    def test_material_save_stops_if_submission_changes_while_prompt_is_open(self):
        h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1','Cotton']},
              menu_choices=['Saree (SAR)','Correct fabric / material','Save material'])
        def changed_submission(params):
            if 'Save material' in params.get('WFMenuItems',[]):
                self.file(h,'register/NEW/pbs-sar-001.json')['data']['submittedAt']='another submission'
        h.before_menu=changed_submission
        h.run(build.fix_product({'filename':'test'}))
        self.assertIn('Submission changed',h.alerts)
        self.assertEqual(h.saves,[])

    def test_client_prices_weight_and_cancellation_remain_new_only(self):
        current=self.folder('register/NEW').pop()
        current['data']['productStatus']='LIVE'
        self.folder('register/LIVE').append(current)
        for choice in ['Correct weight','Correct the prices','Wrong SKU: cancel this submission']:
            h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1']},
                  menu_choices=['Saree (SAR)',choice])
            h.run(build.fix_product({'filename':'test'}))
            self.assertIn('Already being listed',h.alerts)
            self.assertEqual(h.saves,[])

    def test_client_register_shows_supplied_or_missing_material_without_writes(self):
        for value in ['', 'Cotton & linen']:
            self.set_material(value)
            h=PreviewHarness(copy.deepcopy(self.tree),{'answers':['1']},
                  menu_choices=['Find a product','Saree (SAR)','Finish'])
            h.run(build.client_register({'filename':'test'}))
            details=next(x['message'] for x in h.alert_details if x['title']==self.row['sku'])
            self.assertIn('Fabric / material: '+(value or 'Not provided'),details)
            self.assertEqual(h.saves,[])

    def test_csv_round_trips_material_with_commas_and_quotes(self):
        value='Cotton, "silk" blend'
        self.set_material(value)
        h=PreviewHarness(copy.deepcopy(self.tree),menu_choices=['Export to Numbers','Products'])
        h.run(build.register({'filename':'test'}))
        output=next(data for path,data in h.saves if path.endswith('.csv'))
        self.assertEqual(list(csv.DictReader(io.StringIO(output)))[0]['Material'],value)


class MaterialPublicationChecks(unittest.TestCase):
    setUp=agent.AgentRegister.setUp
    write=agent.AgentRegister.write
    move=agent.AgentRegister.move
    ready=agent.AgentRegister.ready
    receipt=agent.AgentRegister.receipt

    def test_current_material_survives_transitions_and_must_match_fresh_description(self):
        self.row['material']='Cotton & silk blend'
        self.write('register/NEW/pbs-sar-001.json',self.row)
        self.ready()
        for fields in [{},{'descriptionHtml':'<p>Silk saree.</p>'}]:
            with self.assertRaisesRegex(RegisterError,'fabric/material'):
                self.move('publish',receipt=self.receipt(**fields))
        self.move('publish',receipt=self.receipt(descriptionHtml='<p><strong>Fabric / material:</strong> Cotton &amp; silk blend</p>'))
        self.assertEqual(self.register.snapshot(self.sku)['row']['material'],self.row['material'])

    def test_blank_legacy_material_needs_no_new_claim_or_receipt_field(self):
        verify_material_description({}, {})
        verify_material_description({'material':''}, {})

    def test_separate_declared_contents_from_material_without_altering_composition(self):
        sku = 'PBS-SKZ-019'
        self.assertEqual(listing_material(sku, 'Pure cotton. Set includes: top and bottom only.'),
                         ('Pure cotton.', ('top', 'bottom')))
        self.assertEqual(listing_material(sku, 'Silk-cotton blend, top and dupatta only'),
                         ('Silk-cotton blend', ('top', 'dupatta')))
        self.assertEqual(listing_material(sku, 'Top and dupatta are pure cotton'),
                         ('Top and dupatta are pure cotton', None))
        self.assertEqual(listing_material(sku, 'This is a kurta set with only a kurta, inner lining for the kurta and a dupatta. Heavy embroidered kurta with shantoon lining.'),
                         ('Heavy embroidered kurta with shantoon lining.', ('top', 'lining', 'dupatta')))
        row = {'sku': sku, 'material': 'Pure cotton. Set includes: top and bottom only.'}
        verify_material_description(row, {'descriptionHtml': '<p>Set includes: top and bottom only.</p><p><strong>Fabric / material:</strong> Pure cotton.</p>'})
        with self.assertRaisesRegex(RegisterError, 'outside the Fabric'):
            verify_material_description(row, {'descriptionHtml': '<p>Fabric / material: Pure cotton. Set includes: top and bottom only.</p>'})
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            listing_material(sku, 'Only top and dupatta. Only top and bottom.')

    def test_visible_register_escapes_material_and_makes_it_searchable(self):
        self.row['material']='Cotton & <linen>'
        self.write('register/NEW/pbs-sar-001.json',self.row)
        html,_=render(self.root)
        self.assertIn('Fabric / material: Cotton &amp; &lt;linen&gt;',html)
        self.assertIn('cotton &amp; &lt;linen&gt;',html)

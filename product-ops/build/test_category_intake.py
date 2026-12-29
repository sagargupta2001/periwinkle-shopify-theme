"""Execute the category gate on isolated shortcut fixtures; no iCloud writes."""
import copy
import json
import unittest

import build
from operations_config import NEW_PRODUCT_CATEGORIES, NEW_PRODUCT_CATEGORY_REASONS
import test_operations_v2 as ops
from test_photo_links import PreviewHarness


class CategoryIntake(unittest.TestCase):
    def tree(self, policy=None, reasons=True):
        settings = {'rootId':build.ROOT_ID,'schemaVersion':2,'mode':'active','minimumShortcutBuild':22}
        if policy is not None:
            settings['newProductCategories'] = policy
        if reasons:
            settings['newProductCategoryReasons'] = NEW_PRODUCT_CATEGORY_REASONS
        return ops.PhoneFlowChecks.complete_tree(None, [
            {'name':'settings.json','data':settings},
            {'name':'sku-start.json','data':{code:0 for _,code in build.CATEGORIES}}])

    def test_paused_categories_stop_before_numbering_photos_and_writes(self):
        for label, code in build.CATEGORIES:
            if code not in {'SAR','MIN','RED'}:
                continue
            for make in (build.new_product, build.client_bundle):
                with self.subTest(code=code, make=make.__name__):
                    choices = (['New Product'] if make == build.client_bundle else []) + [f'{label} ({code})']
                    h = PreviewHarness(self.tree(NEW_PRODUCT_CATEGORIES), {'answers':['1']}, menu_choices=choices[-1:])
                    shortcut = make({'filename':'test'})
                    if make == build.client_bundle:
                        # PreviewHarness treats menus as value pickers. Execute
                        # the actual packaged New Product branch in isolation;
                        # test_role_bundles verifies all branch/root bindings.
                        group=shortcut.actions[1]['WFWorkflowActionParameters']['GroupingIdentifier']
                        cases=[i for i,a in enumerate(shortcut.actions) if
                               a['WFWorkflowActionParameters'].get('GroupingIdentifier')==group and
                               a['WFWorkflowActionParameters'].get('WFControlFlowMode')==1]
                        begin=next(i for i in cases if shortcut.actions[i]['WFWorkflowActionParameters']['WFMenuItemTitle']=='New Product')
                        end=next(i for i in cases if i>begin)
                        shortcut.actions=[shortcut.actions[0]]+shortcut.actions[begin+1:end]
                    h.run(shortcut)
                    self.assertTrue(h.exited)
                    self.assertIn('New products paused', h.alerts)
                    self.assertEqual(h.saves, [])
                    self.assertEqual(h.previews, [])
                    self.assertEqual(h.answers, ['1'])
                    self.assertNotIn('numbers',h.variables)

    def test_every_enabled_category_can_finish_new_product(self):
        for label,code in build.CATEGORIES:
            if NEW_PRODUCT_CATEGORIES[code] != 'enabled':
                continue
            with self.subTest(code=code):
                answers = ['1'] + (['Red'] if code == 'ACC' else []) + ['100','200','500','Cotton'] + (['2'] if code == 'SKZ' else [])
                h = PreviewHarness(self.tree(NEW_PRODUCT_CATEGORIES),
                    {'answers':answers,
                     'photoSelections':[[{'name':'one','extension':'jpeg'}]]},
                    menu_choices=[f'{label} ({code})'] + (['New item'] if code == 'ACC' else []) + ['Save this product and gallery','Finish for now'])
                h.run(build.new_product({'filename':'test'}))
                path=f'register/NEW/pbs-{code.lower()}-001.json'
                saved=json.loads(next(value for target,value in h.saves if target == path))
                self.assertEqual(saved['sku'],f'PBS-{code}-001')
                self.assertEqual(saved['material'],'Cotton')
                quantity = 2 if code == 'SKZ' else 1
                self.assertEqual(saved['initialQuantity'],quantity)
                submission=json.loads(next(value for target,value in h.saves if target == f'products/pbs-{code.lower()}-001.json'))
                self.assertEqual(submission['initialQuantity'],quantity)

    def test_retired_number_is_refused_before_intake(self):
        tree = self.tree(NEW_PRODUCT_CATEGORIES)
        product_dir = next(folder for folder in tree if folder["name"] == "products")
        product_dir["children"].append({"name": "_retired", "children": [
            {"name": "pbs-skz-018.json", "data": {"sku": "PBS-SKZ-018", "state": "retired"}}]})
        h = PreviewHarness(tree, {"answers": ["18"]}, menu_choices=["Salwar Kameez (SKZ)"])
        h.run(build.new_product({"filename": "test"}))
        self.assertIn("SKU retired", h.alerts)
        self.assertEqual(h.saves, [])

    def test_same_compiled_shortcut_obeys_changed_shared_policy(self):
        s=build.new_product({'filename':'test'})
        policy=copy.deepcopy(NEW_PRODUCT_CATEGORIES)
        for state,allowed in [('paused',False),('enabled',True),('paused',False)]:
            with self.subTest(state=state):
                policy['SAR']=state
                h=PreviewHarness(self.tree(copy.deepcopy(policy)),
                    {'answers':['1','100','200','500',''],
                     'photoSelections':[[{'name':'one','extension':'jpeg'}]]},
                    menu_choices=['Saree (SAR)','Save this product and gallery','Finish for now'])
                h.run(s)
                self.assertEqual(any(p.startswith('products/') for p,_ in h.saves),allowed)

    def test_missing_or_invalid_policy_stops_new_intake_without_writes(self):
        for policy in (None,{}, {'SAR':'yes'}, {'MIN':'enabled'}, {'SAR':''}):
            with self.subTest(policy=policy):
                h=PreviewHarness(self.tree(policy),menu_choices=['Saree (SAR)'])
                h.run(build.new_product({'filename':'test'}))
                self.assertIn('Category settings need review',h.alerts)
                self.assertEqual(h.saves,[])

    def test_pause_reason_is_optional_and_existing_lookup_still_works(self):
        h=PreviewHarness(self.tree(NEW_PRODUCT_CATEGORIES,reasons=False),menu_choices=['Miniature (MIN)'])
        h.run(build.new_product({'filename':'test'}))
        self.assertIn('New products paused',h.alerts)
        s=build.Store('Existing lookup',{'filename':'test'},build.PURPLE,guard=True)
        s.ask_existing_sku()
        h=PreviewHarness(self.tree(NEW_PRODUCT_CATEGORIES),{'answers':['4']},menu_choices=['Saree (SAR)'])
        h.run(s)
        self.assertNotIn('New products paused',h.alerts)
        self.assertEqual(h.answers,[])
        self.assertEqual(h.saves,[])


if __name__=='__main__':
    unittest.main()

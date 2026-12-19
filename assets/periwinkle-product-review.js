/*
  Periwinkle product review: TEMPORARY, remove before launch.

  Opening the start page turns review mode on for this device, and product pages
  then show the review box. Each answer is saved on the device straight away.
  "Send my answers" posts the unsent ones to Shopify as a single moderated blog
  comment. See docs/product-review.md.

  Sending is a normal page submit on purpose. Shopify checks every comment for
  bots and sometimes sends the visitor to a robot check page, which only works
  when the browser itself submits the form. An answer counts as sent only once
  Shopify confirms it on the review article.
*/
(() => {
  const STATE_KEY = 'periwinkle-review';
  const LIST_KEY = 'periwinkle-review-products';
  const LIST_MAX_AGE = 10 * 60 * 1000;
  const PAGE_SIZE = 250;
  const MAX_BODY = 4000;
  const REMIND_AT = 20;
  const CAPTCHA_WAIT = 15 * 1000;

  /* { on, answers: { [productId]: { sku, verdict, topics, note, sent } }, sending: [productId] } */
  const readState = () => {
    let state = null;
    try {
      state = JSON.parse(localStorage.getItem(STATE_KEY));
    } catch (error) {
      /* Unreadable state is treated as none. */
    }
    return { on: false, answers: {}, sending: [], ...state };
  };

  const updateState = (change) => {
    const state = readState();
    change(state);
    try {
      localStorage.setItem(STATE_KEY, JSON.stringify(state));
      return true;
    } catch (error) {
      return false;
    }
  };

  const unsentAnswers = () => Object.entries(readState().answers).filter(([, answer]) => !answer.sent);

  /* One line per answer, with each line of the client's note marked by ">", so
     a batch can be split apart reliably. No links: they look like spam. */
  const formatAnswer = ([id, { sku, verdict, topics, note }]) => {
    const line = `= ${sku} | ${id} | ${verdict}`;
    if (verdict === 'good') return line;
    const noteLines = note.split(/\r?\n/).map((text) => `> ${text}`);
    return [`${line} | ${topics.join(', ') || 'Not ticked'}`, ...noteLines].join('\n');
  };

  /* As many unsent answers as fit in one comment; the rest go in the next. */
  const buildBatch = () => {
    const ids = [];
    let body = '';
    for (const entry of unsentAnswers()) {
      const text = formatAnswer(entry);
      if (ids.length && body.length + text.length + 1 > MAX_BODY) break;
      body += `${body ? '\n' : ''}${text}`;
      ids.push(entry[0]);
    }
    return { ids, body };
  };

  const loadProducts = async (root) => {
    try {
      const cached = JSON.parse(sessionStorage.getItem(LIST_KEY));
      if (cached && Date.now() - cached.savedAt < LIST_MAX_AGE) return cached.products;
    } catch (error) {
      /* No usable cache; fetch below. */
    }

    const products = [];
    for (let page = 1; ; page += 1) {
      const response = await fetch(`${root.replace(/\/$/, '')}/products.json?limit=${PAGE_SIZE}&page=${page}`);
      if (!response.ok) throw new Error(`Product list returned ${response.status}`);
      const batch = (await response.json()).products;
      products.push(
        ...batch.map(({ id, handle, variants }) => ({ id, handle, sku: (variants[0] && variants[0].sku) || '' }))
      );
      if (batch.length < PAGE_SIZE) break;
    }

    /* SKU order keeps each category together. */
    products.sort((a, b) => a.sku.localeCompare(b.sku, 'en', { numeric: true }) || a.id - b.id);

    try {
      sessionStorage.setItem(LIST_KEY, JSON.stringify({ savedAt: Date.now(), products }));
    } catch (error) {
      /* Only a cache. */
    }
    return products;
  };

  /* The next unanswered product after the current one, wrapping to the start. */
  const findNext = (products, answers, currentId) => {
    const start = products.findIndex(({ id }) => String(id) === currentId) + 1;
    return [...products.slice(start), ...products.slice(0, start)].find(
      ({ id }) => !answers[id] && String(id) !== currentId
    );
  };

  class PeriwinkleProductReview extends HTMLElement {
    connectedCallback() {
      const { page, sent } = this.dataset;
      const find = (name) => this.querySelector(`[data-review-${name}]`);
      this.progress = find('progress');
      this.next = find('next');
      this.outbox = find('outbox');
      this.unsent = find('unsent');
      this.sendButton = find('send');
      this.sendError = find('send-error');
      this.form = this.querySelector('form');

      if (page === 'start' && !updateState((state) => Object.assign(state, { on: true }))) {
        this.progress.textContent = "This browser can't save your answers. Please turn off private browsing.";
        return;
      }

      const designMode = window.Shopify && window.Shopify.designMode;
      if (page === 'product' && !readState().on && !designMode) return;
      this.hidden = false;

      if (page === 'sent' && sent === 'true') {
        updateState((state) => {
          state.sending.forEach((id) => {
            if (state.answers[id]) state.answers[id].sent = true;
          });
          state.sending = [];
        });
      }

      if (page === 'product') this.setUpAnswers(find);
      if (page === 'start') this.setUpExit(find('exit'));
      if (this.form) {
        this.sendButton.addEventListener('click', () => this.send());
        this.prepareCaptcha();
      }

      /* Coming back with the browser's Back button restores an old copy. */
      this.onPageShow = (event) => {
        if (event.persisted) window.location.reload();
      };
      window.addEventListener('pageshow', this.onPageShow);

      this.refresh();
    }

    disconnectedCallback() {
      window.removeEventListener('pageshow', this.onPageShow);
    }

    setUpExit(button) {
      button.addEventListener('click', () => {
        updateState((state) => Object.assign(state, { on: false }));
        this.next.hidden = true;
        button.hidden = true;
        this.progress.textContent = 'The review box is hidden. Open this page again to bring it back.';
      });
    }

    setUpAnswers(find) {
      this.status = find('status');
      this.changesButton = find('changes');
      this.panel = find('panel');
      this.note = find('note');
      this.topics = [...this.querySelectorAll('[data-review-topic]')];

      find('good').addEventListener('click', () => this.answer('good'));
      find('save').addEventListener('click', () => this.answer('changes'));
      this.changesButton.addEventListener('click', () => {
        this.togglePanel(this.panel.hidden);
        if (!this.panel.hidden) this.note.focus();
      });

      const previous = readState().answers[this.dataset.productId];
      if (!previous) return;
      this.note.value = previous.note;
      this.topics.forEach((topic) => {
        topic.checked = previous.topics.includes(topic.value);
      });
      this.showAnswered(previous.verdict);
    }

    togglePanel(open) {
      this.panel.hidden = !open;
      this.changesButton.setAttribute('aria-expanded', String(open));
    }

    answer(verdict) {
      const { productId, sku } = this.dataset;
      const changes = verdict === 'changes';
      const note = changes ? this.note.value.trim() : '';
      if (changes && !note) {
        this.showStatus('Please write what needs correcting first.', 'error');
        this.note.focus();
        return;
      }

      const topics = changes ? this.topics.filter(({ checked }) => checked).map(({ value }) => value) : [];
      const saved = updateState((state) => {
        state.answers[productId] = { sku, verdict, topics, note, sent: false };
        /* A batch that was started but never confirmed may hold the old answer. */
        state.sending = state.sending.filter((id) => id !== productId);
      });
      if (!saved) {
        this.showStatus("This browser couldn't save your answer. Please turn off private browsing.", 'error');
        return;
      }

      this.showAnswered(verdict);
      this.status.focus({ preventScroll: true });
      this.refresh();
    }

    showAnswered(verdict) {
      this.showStatus(
        verdict === 'good' ? '✓ You marked this product as good.' : '✓ Your changes for this product are saved.'
      );
      this.togglePanel(false);
      this.changesButton.textContent = verdict === 'good' ? 'Needs changes' : 'Edit my changes';
      this.next.dataset.primary = '';
    }

    showStatus(message, state = '') {
      this.status.textContent = message;
      this.status.dataset.state = state;
      this.status.hidden = false;
    }

    async refresh() {
      const count = unsentAnswers().length;
      this.outbox.hidden = !count;
      if (this.unsent) {
        const answers = count === 1 ? '1 answer' : `${count} answers`;
        this.unsent.textContent =
          count >= REMIND_AT ? `${answers} not sent yet. Please send them now.` : `${answers} not sent yet`;
        this.sendButton.classList.toggle('periwinkle-review__button--secondary', count < REMIND_AT);
      }

      try {
        const products = await loadProducts(this.dataset.root);
        const { on, answers } = readState();
        if (this.dataset.page === 'start' && !on) return;

        const done = products.filter(({ id }) => answers[id]).length;
        const next = findNext(products, answers, this.dataset.productId);
        const finished = done === products.length;
        this.progress.textContent = finished
          ? `All ${done} products reviewed. Thank you!`
          : `${done} of ${products.length} reviewed`;
        this.next.hidden = !next;
        if (!next) return;
        this.next.href = `${this.dataset.root.replace(/\/$/, '')}/products/${next.handle}`;
        if (this.dataset.page !== 'product' && done) this.next.textContent = 'Continue reviewing';
      } catch (error) {
        /* Answers can still be saved and sent without the product list. */
        console.error(error);
        this.progress.textContent = "The product list didn't load. Please refresh this page.";
      }
    }

    get captchaActive() {
      return Boolean(window.Shopify && window.Shopify.captcha);
    }

    /* Shopify's captcha script gets a form ready when someone first edits it.
       This form has nothing to edit, so announce a change on its behalf.
       Without this, the script swallows the first submit. */
    prepareCaptcha() {
      const announce = () => this.form.dispatchEvent(new Event('change', { bubbles: true }));
      if (document.readyState === 'complete') announce();
      else window.addEventListener('load', announce, { once: true });
    }

    async captchaReady() {
      const deadline = Date.now() + CAPTCHA_WAIT;
      while (this.captchaActive && this.form.dataset.hcaptchaBound !== 'true') {
        if (Date.now() > deadline) throw new Error("Shopify's captcha script didn't load");
        await new Promise((resolve) => setTimeout(resolve, 200));
      }
    }

    async send() {
      const { ids, body } = buildBatch();
      if (!ids.length) return;

      this.sendError.hidden = true;
      this.sendButton.disabled = true;
      this.sendButton.textContent = 'Sending…';

      try {
        await this.captchaReady();
        this.form.elements['comment[body]'].value = body;
        updateState((state) => Object.assign(state, { sending: ids }));
        this.form.requestSubmit();
        /* The page changes on success, so still being here means it stalled. */
        await new Promise((resolve) => setTimeout(resolve, CAPTCHA_WAIT * 2));
        throw new Error('Sending stalled');
      } catch (error) {
        console.error(error);
        this.sendButton.disabled = false;
        this.sendButton.textContent = 'Send my answers';
        this.sendError.textContent = "Your answers didn't send, but they are still saved here. Please try again.";
        this.sendError.hidden = false;
      }
    }
  }

  if (!customElements.get('periwinkle-product-review')) {
    customElements.define('periwinkle-product-review', PeriwinkleProductReview);
  }
})();

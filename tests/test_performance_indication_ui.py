"""Offline rendering checks for the optional performance indicator."""
from pathlib import Path
import shutil
import subprocess
import unittest

from test_faq import Page


ROOT = Path(__file__).resolve().parents[1]


class PerformanceIndicationUiTests(unittest.TestCase):
    def test_optional_control_has_label_status_and_visible_focus(self):
        html = (ROOT / 'web/index.html').read_text()
        page = Page(html)
        elements = {attrs.get('id'): (tag, attrs) for tag, attrs in page.elements}
        tag, attrs = elements['performance-indication']
        self.assertEqual(tag, 'details')
        self.assertNotIn('open', attrs)
        self.assertEqual(elements['performance-objective'][0], 'select')
        self.assertTrue(any(tag == 'label' and attrs.get('for') == 'performance-objective'
                            for tag, attrs in page.elements))
        self.assertEqual(elements['performance-result'][1].get('role'), 'status')
        self.assertNotIn('name', elements['performance-objective'][1])
        self.assertLess(html.index('</form>'), html.index('id="performance-objective"'))
        self.assertIn('#performance-objective:focus-visible', (ROOT / 'web/style.css').read_text())
        self.assertIn('não avalia a qualidade', html)
        self.assertIn('Pequenas diferenças', html)

    def test_status_refresh_precedes_unchanged_table_shortcut(self):
        source = (ROOT / 'web/app.js').read_text()
        render = source.split('function render(state){', 1)[1]
        self.assertLess(render.index('renderPerformanceIndication(state.performance_indication)'),
                        render.index('if(signature===lastState)return'))

    @unittest.skipUnless(shutil.which('node'), 'Node is required for offline JavaScript rendering checks')
    def test_objective_changes_polling_fallback_and_untrusted_names(self):
        # Execute the actual renderer and its actual event binding with a minimal DOM.
        # No browser, HTTP server, Ollama, network call or third-party package is needed.
        script = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('web/app.js', 'utf8');
const renderer = source.slice(source.indexOf('function renderPerformanceIndication('), source.indexOf('function render(state)'));
const binding = source.split('\n').find(line => line.startsWith("$('performance-objective').addEventListener"));
class Element {
  constructor() { this.textContent = ''; this.value = ''; this.children = []; this.listeners = {}; }
  set innerHTML(_value) { throw new Error('Untrusted text must never be rendered as HTML'); }
  append(item) { this.children.push(item); }
  replaceChildren(fragment) { this.children = fragment.children; }
  addEventListener(type, listener) { this.listeners[type] = listener; }
}
const nodes = Object.fromEntries(['performance-objective', 'performance-result', 'performance-candidates'].map(id => [id, new Element()]));
nodes['performance-objective'].value = 'tokens_per_s';
let announcements = 0;
const sandbox = {
  $: id => nodes[id],
  setText: (id, text) => { announcements++; nodes[id].textContent = text; },
  document: {createElement: () => new Element(), createDocumentFragment: () => new Element()},
  fetch: () => { throw new Error('Objective selection must not issue requests'); },
  lastPerformanceIndication: null,
};
vm.createContext(sandbox);
vm.runInContext(renderer + '\n' + binding, sandbox);
const render = sandbox.renderPerformanceIndication;
const result = () => nodes['performance-result'].textContent;
const rows = () => nodes['performance-candidates'].children.map(item => item.textContent);
const candidate = (model, median, valid_repetitions = 2) => ({model, median, valid_repetitions});
const maliciousName = '<img src=x onerror=alert(1)>';
const state = {
  tokens_per_s: {status: 'recommended', reason: null, winners: [maliciousName], candidates: [candidate(maliciousName, 30), candidate('Beta', 20)]},
  first_text_s: {status: 'recommended', reason: null, winners: ['Beta'], candidates: [candidate(maliciousName, 0.2), candidate('Beta', 0)]},
};
render(state);
assert.equal(result(), 'Destaque neste objetivo: ' + maliciousName + '.');
assert.ok(rows()[0].startsWith(maliciousName + ' · mediana: 30 tokens/s'));
const beforePoll = announcements;
render(state);
assert.equal(announcements, beforePoll, 'unchanged polling must not repeat the status announcement');
nodes['performance-objective'].value = 'first_text_s';
nodes['performance-objective'].listeners.change();
assert.equal(result(), 'Destaque neste objetivo: Beta.');
assert.ok(rows()[1].includes('mediana: 0 s · 2 repetições válidas'));
render(state);
assert.equal(nodes['performance-objective'].value, 'first_text_s');
assert.equal(result(), 'Destaque neste objetivo: Beta.');
render({first_text_s: {status: 'tie', reason: null, winners: ['Alpha', 'Beta'], candidates: [candidate('Alpha', 1), candidate('Beta', 1)]}});
assert.equal(result(), 'Empate neste objetivo: Alpha, Beta.');
render({first_text_s: {status: 'insufficient_data', reason: 'too_few_samples', winners: [], candidates: [candidate('Alpha', null, 0), candidate('Beta', 0.5, 1)]}});
assert.match(result(), /Dados insuficientes: Use ao menos três execuções/);
assert.ok(rows()[0].includes('indisponível s · 0 repetições válidas'));
for (const reason of ['active', 'no_comparison', 'unsuccessful', 'too_few_models', 'inconsistent_runs']) {
  render({first_text_s: {status: 'insufficient_data', reason, winners: [], candidates: []}});
  assert.match(result(), /^Dados insuficientes:/);
  assert.equal(rows().length, 0);
}
render(state);
render(undefined);
assert.match(result(), /^Indicativo indisponível/);
assert.deepEqual(rows(), []);
nodes['performance-objective'].listeners.change();
assert.match(result(), /^Indicativo indisponível/);
render({first_text_s: {status: 'recommended', winners: ['Alpha'], candidates: [candidate('Alpha', 1), candidate('Beta', 1.000000000000001)]}});
assert.ok(rows()[1].includes('1,000000000000001 s'), 'small differences must not be rounded into apparent ties');
"""
        completed = subprocess.run([shutil.which('node'), '-'], input=script, text=True,
                                   cwd=ROOT, capture_output=True, timeout=15)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)


if __name__ == '__main__':
    unittest.main()

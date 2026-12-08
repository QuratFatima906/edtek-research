// How Compute Engine turns LaTeX (what a MathLive field holds) into MathJSON.
// raw = structure as the child wrote it; canonical = CE's normalised/evaluated form.
// Run: node probe-ce.mjs   (synthetic inputs only)
import { ComputeEngine } from '@cortex-js/compute-engine';

const ce = new ComputeEngine();
const cases = [
  ['fraction', '\\frac{1}{2}+\\frac{1}{3}'],
  ['unsimplified fraction', '\\frac{2}{4}'],
  ['mixed number (no space)', '1\\frac{1}{2}'],
  ['typed slash', '1/2+1/3'],
  ['typed "1 1/2"', '1 1/2'],
  ['nested division', '1/(2+1)/3'],
  ['division sign', '3\\div4'],
  ['decimal', '0.1+0.2'],
  ['equation', '3x+5=20'],
  ['ratio colon', '12:18'],
  ['times sign', '6\\times\\frac{2}{3}'],
  ['percent', '25\\%'],
];

for (const [label, latex] of cases) {
  const raw = ce.parse(latex, { form: 'raw' });
  const canon = ce.parse(latex);
  let value = '';
  try { value = canon.evaluate().latex; } catch (e) { value = `ERR ${e.message}`; }
  console.log(`\n# ${label}: ${latex}`);
  console.log('  raw      ', JSON.stringify(raw.json));
  console.log('  canonical', JSON.stringify(canon.json));
  console.log('  evaluate ', value, canon.isValid ? '' : '(INVALID)');
}

// save_drawing.js <planRec> <stamp> <branch> : puts a drawing made by hand on its floor plan as the new draft (image + spec from this repo).
'use strict';
const { execSync } = require('child_process');
const CLI = 'C:\\Users\\elrev\\nal-tools\\node_modules\\.bin\\airtable-mcp.cmd', B = 'apptje1j6eTAYuPos', T = 'tblVZwCDe4tuXdR3A';
const [rec, stamp, branch] = process.argv.slice(2); if (!/^rec[A-Za-z0-9]{14}$/.test(rec || '') || !stamp || !branch) { console.error('usage: node save_drawing.js <planRec> <stamp> <branch>'); process.exit(1); }
const raw = `https://raw.githubusercontent.com/Pakalolo0420/nal-deals/${branch}/`;
(async () => {
  const spec = JSON.parse(await (await fetch(`${raw}floorplan-jobs/${rec}-${stamp}.json`)).text());
  const day = new Date().toLocaleDateString('en-CA', { timeZone: 'America/Chicago' });
  const fields = { fld5t9wrRlm7nb38O: [{ url: `${raw}layouts/${rec}-${stamp}.png`, filename: `NAL layout - ${spec.title}.png` }], fldZOfhlkxnxXj6z1: JSON.stringify(spec), fldavpBatJajVn42N: 'Drafted', fldq52IVb7DrLeCoD: '', fld4XbdERuekH8Zne: day };
  const out = execSync(`"${CLI}" update-records-for-table --input - -q`, { input: JSON.stringify({ baseId: B, tableId: T, records: [{ id: rec, fields }] }), maxBuffer: 1 << 26, windowsHide: true }).toString();
  console.log(rec, JSON.parse(out).records ? 'saved' : out.slice(0, 300));
})().catch((e) => { console.error(e.message); process.exit(1); });

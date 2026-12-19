<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg" />
  <img src="./assets/header-light.svg" width="100%" alt="Nikhil Pratap Singh. I build AI systems that businesses can actually trust." />
</picture>

<br />

<a href="https://nickfuse21.github.io/Nickfuse21/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/site-dark.svg" /><img src="./assets/site-light.svg" width="100%" alt="Open the interactive portfolio" /></picture></a>

<br />

I'm a machine learning engineer who cares more about what happens after the demo. Most of my work sits between a model and the business that depends on it: the data pipeline in front, the API around it, the decision logic, and the logging that lets someone explain what it did on a Tuesday three weeks ago.

Lately that means agentic systems. Software that watches, reasons and acts, but only inside limits people can see and override.

<br />

### Human in the loop

My agents never act on anything risky without a person signing off. Here, that person is you. Read the proposal, make the call, and the agent will play out what happens next and write your decision to the audit log below.

<!-- LOOP:START -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/loop-dark.svg?r=2" />
  <img src="./assets/loop-light.svg?r=2" width="100%" alt="Pending decision for round 2" />
</picture>

<p>
  <a href="https://github.com/Nickfuse21/Nickfuse21/issues/new?title=loop%3A%20approve%20%232&body=Just%20press%20Submit.%20The%20agent%20will%20act%20on%20your%20call%20and%20update%20the%20profile%20in%20about%20a%20minute."><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-approve-dark.svg" /><img src="./assets/btn-approve-light.svg" height="52" alt="Approve" /></picture></a>
  &nbsp;
  <a href="https://github.com/Nickfuse21/Nickfuse21/issues/new?title=loop%3A%20reject%20%232&body=Just%20press%20Submit.%20The%20agent%20will%20act%20on%20your%20call%20and%20update%20the%20profile%20in%20about%20a%20minute."><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-reject-dark.svg" /><img src="./assets/btn-reject-light.svg" height="52" alt="Reject" /></picture></a>
</p>

<sub>1 decision so far from 1 reviewer · 1 approved · 0 rejected · Each button opens a pre-filled issue; just press Submit.</sub>

<details>
<summary><b>Audit log</b></summary>
<br />

| Round | Reviewer | Decision | What happened |
|:--|:--|:--|:--|
| 001 | [@Nickfuse21](https://github.com/Nickfuse21) | Approved · Reorder 400 units from Supplier B | Order placed. Stock-out avoided; holding cost up 2.1%. |

</details>
<!-- LOOP:END -->

<br />

### Selected work

<br />

**Autonomous AI Ops Manager** &nbsp;·&nbsp; [Repository](https://github.com/Nickfuse21/autonomous-ai-ops-manager)
<br />
<sub>Python · FastAPI · Multi-agent</sub>

A local-first decision engine for business operations. It spots a problem, proposes an action, waits for a person to approve it, carries it out and checks whether it worked. Every step is written to an audit log, so any decision can be traced back to the rule, forecast or reasoning that produced it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/ops-dark.svg" />
  <img src="./assets/ops-light.svg" width="100%" alt="Agent lifecycle: ingest, detect, decide, human approval, execute, evaluate, then learn and repeat." />
</picture>

<details>
<summary><b>Under the hood</b></summary>
<br />

- **Hybrid scoring.** Every proposal carries a rule check, a forecast score and a reasoning score, so it is never a black-box guess.
- **Approval gates.** Actions wait for a person to sign off before they run, exactly like the game above.
- **Audit trail.** Inputs, scores, the decision and its outcome are persisted, so any action can be explained later.
- **Scenario simulator.** Replay what-if situations and watch the trend dashboard before trusting the agents with real data.

</details>

<br /><br />

**OCR Pilot** &nbsp;·&nbsp; Private beta
<br />
<sub>Python · ONNX · CPU only</sub>

Document OCR built for Indian paperwork: mixed Hindi and English, Sanskrit, handwriting, invoices, GST and ID fields. It runs on an ordinary CPU and returns clean JSON, Markdown or Excel. On my benchmark set it reads printed English at 99.7% and Hindi at 97.8% character accuracy.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/ocr-dark.svg" />
  <img src="./assets/ocr-light.svg" width="100%" alt="A scanned Hindi and English invoice goes in, structured JSON comes out." />
</picture>

<details>
<summary><b>Under the hood</b></summary>
<br />

- **Hybrid Devanagari reading.** A fast line detector finds the text, then a second recogniser re-reads Hindi lines and the more confident answer wins.
- **Handwriting mode.** Switches on automatically when printed-text confidence drops, so a scribbled note on a printed bill is still read.
- **Field extraction.** GSTIN, PAN, IFSC, totals and dates are pulled out and checksum-validated, not just copied.
- **Built for messy input.** Blurred phone photos, skewed scans and low light are part of the test suite, not an afterthought.

</details>

<br />

### How I work

**Production over prototype.** A model is finished when it is deployed, monitored and someone else can run it.<br />
**APIs first.** Clear contracts and typed responses before any UI.<br />
**Tested and logged.** If it can fail, there is a test for it and a log line that says why.<br />
**Autonomy with a brake.** Agents act on their own only where a human has agreed they can.

<br />

### Tools I reach for

<sub>BACKEND</sub> &nbsp; Python, FastAPI, REST, Git<br />
<sub>ML</sub> &nbsp; PyTorch, TensorFlow, scikit-learn, NumPy, pandas<br />
<sub>DATA</sub> &nbsp; PostgreSQL, MySQL<br />
<sub>FRONTEND</sub> &nbsp; React, TypeScript

<br />

### Get in touch

Open to Software Engineer and AI Engineer roles on product teams.

[LinkedIn](https://linkedin.com/in/nikhil-pratap-singh-5336122b4) &nbsp;·&nbsp; [Email](mailto:nikhilpratap5683@gmail.com) &nbsp;·&nbsp; [Instagram](https://instagram.com/_theogre)

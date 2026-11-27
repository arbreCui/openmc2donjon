# Handoff Runbook

Run these commands from the converter repository root with its Python
environment active. The scripts read benchmark data from the local DRAGON
checkout. Set `OPENMC2DONJON_ROOT` to that checkout when using a custom layout.

Run the C5G7 acceptance:

```bash
bash examples/donjon_openmc2donjon/run_acceptance.sh
```

Run only the DONJON handoff smoke:

```bash
bash examples/donjon_openmc2donjon/run_handoff_smoke.sh
```

Regenerate fresh C5G7 outputs and rerun DONJON:

```bash
bash examples/donjon_openmc2donjon/run_production_pipeline_smoke.sh
```

Validate the handoff manifest:

```bash
python examples/donjon_openmc2donjon/validate_handoff_case_manifests.py --check
```

Validate the accepted baseline manifest:

```bash
python examples/donjon_openmc2donjon/validate_accepted_baseline.py --check
```

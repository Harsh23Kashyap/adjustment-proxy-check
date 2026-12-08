"""Train and test one cell inside environment/.venv and write its test metrics as JSON.

--source upstream uses experiments/paper/adjustment.py from the cloned repository;
--source package uses src/prior.py with --proxy or --no-proxy.
"""
import argparse
import importlib.util
import json
import os
import sys
import time

os.environ["WANDB_MODE"] = "disabled"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from metadentify.args import get_base_parser  # noqa: E402
from metadentify.train import run_meta_training_pipeline  # noqa: E402

UPSTREAM_NAMES = {"none": "optimal_adjustment_none", "z1": "optimal_adjustment_z1", "both": "optimal_adjustment_both"}


def main():
    outer = argparse.ArgumentParser()
    outer.add_argument("--source", choices=["upstream", "package"], required=True)
    outer.add_argument("--upstream_setup", default="")
    outer.add_argument("--prior", choices=["binary", "nn"], default="binary")
    outer.add_argument("--proxy", default=True, action=argparse.BooleanOptionalAction)
    outer.add_argument("--adjustment", choices=["none", "z1", "both"], required=True)
    outer.add_argument("--out_json", required=True)
    outer.add_argument("--work_dir", required=True)
    known, rest = outer.parse_known_args()

    if known.source == "upstream":
        spec = importlib.util.spec_from_file_location("adjustment", known.upstream_setup)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        name = UPSTREAM_NAMES[known.adjustment]
        cli = ["--experiment_name", name, *rest]
        parser = get_base_parser()
        module.add_args(parser)
        config = vars(parser.parse_args(cli + ["--scm_function_class", known.prior]))
        setup = module.experiment_setup[name](config)
    else:
        import prior
        setup = prior.setup_dict(known.adjustment, known.proxy)
        config = vars(get_base_parser().parse_args(["--experiment_name", setup["experiment_name"], *rest]))

    config["save_dir"] = os.path.join(known.work_dir, "data")
    config["checkpoint_dir"] = os.path.join(known.work_dir, "checkpoints")
    started = time.time()
    model, datamodule, trainer = run_meta_training_pipeline(config=config, setup_dict=setup, logger=False, run_id="cell")
    metrics = trainer.test(model, dataloaders=datamodule.test_dataloader(num_workers=0))
    record = {"source": known.source, "prior": known.prior, "proxy": known.proxy, "adjustment": known.adjustment,
              "config": {k: v for k, v in config.items() if isinstance(v, (int, float, str, bool, type(None)))},
              "test_metrics": metrics, "seconds": round(time.time() - started, 1),
              "epochs_run": trainer.current_epoch}
    with open(known.out_json, "x") as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()

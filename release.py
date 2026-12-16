"""After AutoScientist: status, fetch the trained adapter, convert it for mlx, eval, and publish.

  python release.py status                        # read-only: run status, iterations, win rate, download flag
  python release.py fetch                         # download the best artifact (free) into runs/artifact/<run>/
  python release.py to-mlx                        # PEFT LoRA -> mlx adapter in runs/kaho-adapter-mlx (no base download)
  python release.py check-mlx                     # load 4-bit base + adapter, verify every adapter tensor landed
  python release.py hf   --repo USER/Qwen3.5-4B-Kaho-Karo      # needs `hf auth login` (write token)
  python release.py kaggle --handle USER/qwen3.5-4b-kaho-karo/transformers/default   # needs Kaggle token

Eval after to-mlx (base is the same 4-bit weights used for the 49.33 baseline, so the comparison is fair):
  python eval.py run --data kaho_bench --model mlx-community/Qwen3.5-4B-MLX-4bit --adapter runs/kaho-adapter-mlx --tag kb-qwen-kaho
"""
import argparse, json, shutil, tarfile, zipfile
from pathlib import Path

ROOT = Path(__file__).parent
DATASET = "ee5b3ea3-34eb-44a9-b2fc-64601364193e"
RUN = "b4510675-be76-4b81-863a-02019261e470"   # AutoScientist run 1, launched Tue 15 Dec ~11:12 PM IST
BASE_MLX = "mlx-community/Qwen3.5-4B-MLX-4bit"
ART = ROOT / "runs" / "artifact" / RUN
MLX_AD = ROOT / "runs" / "kaho-adapter-mlx"
RELEASE = ROOT / "runs" / "release"            # what goes to HF / Kaggle


def client():
    from adaption import Adaption
    return Adaption()


def cmd_status(a):
    r = client().autoscientist.get(a.run)
    d = r.model_dump(exclude_none=True)
    for k in ("id", "model", "status", "created_at", "completed_at", "iterations_completed", "max_iterations",
              "best_win_rate", "target_win_rate", "download_available"):
        print(f"{k:22} {d.get(k)}")
    if d.get("best_hyperparams"):
        print("best_hyperparams      ", json.dumps(d["best_hyperparams"], default=str))


def cmd_fetch(a):
    r = client().autoscientist.get(a.run)
    if not r.download_available:
        raise SystemExit(f"not downloadable yet: status={r.status}, iterations={r.iterations_completed}/{r.max_iterations}")
    ART.mkdir(parents=True, exist_ok=True)
    blob = ART.parent / f"{a.run}.bin"
    client().autoscientist.download(a.run).write_to_file(blob)
    print("downloaded", blob, blob.stat().st_size, "bytes")
    if blob.read_bytes()[:4] == b"\x28\xb5\x2f\xfd":   # zstd (the run b4510675 artifact is a .tar.zst)
        from compression import zstd
        tar = ART.parent / f"{a.run}.tar"
        tar.write_bytes(zstd.decompress(blob.read_bytes()))
        blob = tar
    if zipfile.is_zipfile(blob):
        with zipfile.ZipFile(blob) as z:
            for n in z.namelist():   # refuse path traversal
                if n.startswith("/") or ".." in Path(n).parts:
                    raise SystemExit(f"unsafe path in archive: {n}")
            z.extractall(ART)
    elif tarfile.is_tarfile(blob):
        with tarfile.open(blob) as t:
            t.extractall(ART, filter="data")
    else:
        shutil.copy(blob, ART / "artifact.safetensors")
    for p in sorted(ART.rglob("*")):
        if p.is_file():
            print(f"  {p.relative_to(ART)}  {p.stat().st_size}")


def find(name):
    hits = list(ART.rglob(name))
    if not hits:
        raise SystemExit(f"{name} not in {ART}; run fetch, then look at the file list")
    return hits[0]


def cmd_to_mlx(a):
    """PEFT names: base_model.model.<...>.layers.N.<mod>.lora_A.weight  (r, in) / lora_B.weight (out, r).
    mlx_lm names: <model path>.layers.N.<mod>.lora_a  (in, r) / lora_b (r, out)."""
    import re
    import numpy as np
    from safetensors.numpy import load_file, save_file
    cfg = json.loads(find("adapter_config.json").read_text())
    w = load_file(str(find("adapter_model.safetensors")))
    r, alpha = int(cfg["r"]), float(cfg["lora_alpha"])
    pat = re.compile(r"layers\.(\d+)\.(.+)\.lora_([AB])(?:\.default)?\.weight$")
    out, keys, layers = {}, set(), set()
    for k, v in w.items():
        m = pat.search(k)
        if not m:
            raise SystemExit(f"unexpected adapter key {k}; update the mapping")
        n, mod, ab = int(m[1]), m[2], m[3]
        keys.add(mod); layers.add(n)
        out[f"{a.prefix}.layers.{n}.{mod}.lora_{ab.lower()}"] = np.ascontiguousarray(v.T)
    MLX_AD.mkdir(parents=True, exist_ok=True)
    save_file(out, str(MLX_AD / "adapters.safetensors"))
    (MLX_AD / "adapter_config.json").write_text(json.dumps({
        "fine_tune_type": "lora", "num_layers": max(layers) + 1,
        "lora_parameters": {"rank": r, "scale": alpha / r, "dropout": 0.0, "keys": sorted(keys)},
    }, indent=2))
    print(f"{len(out)} tensors, r={r}, alpha={alpha}, layers={len(layers)}, modules={sorted(keys)} -> {MLX_AD}")


def cmd_check_mlx(a):
    """load_weights(strict=False) drops misnamed tensors silently, so compare names explicitly."""
    from mlx.utils import tree_flatten
    from mlx_lm import load
    from safetensors.numpy import load_file
    model, _ = load(BASE_MLX, adapter_path=str(MLX_AD))
    have = {k for k, _ in tree_flatten(model.parameters()) if ".lora_" in k}
    want = set(load_file(str(MLX_AD / "adapters.safetensors")))
    missing = want - have
    print(f"adapter tensors {len(want)}, model lora params {len(have)}, missing {len(missing)}")
    if missing:
        print("first missing:", sorted(missing)[:5], "\nmodel has e.g.:", sorted(have)[:3])
        print("re-run to-mlx with --prefix set to the part before '.layers.' in the model names")
        raise SystemExit(1)
    print("OK: every adapter tensor maps onto the 4-bit base")


def stage():
    """Release folder: the PEFT adapter as trained (open weights, loads on Qwen/Qwen3.5-4B with peft),
    the mlx adapter, the model card as README.md, and the Kaho-Bench files."""
    if RELEASE.exists():
        shutil.rmtree(RELEASE)
    RELEASE.mkdir(parents=True)
    shutil.copy(find("adapter_model.safetensors"), RELEASE / "adapter_model.safetensors")
    cfg = json.loads(find("adapter_config.json").read_text())
    cfg["base_model_name_or_path"] = "Qwen/Qwen3.5-4B"   # trainer wrote its mirror, togethercomputer/Qwen3.5-4B
    (RELEASE / "adapter_config.json").write_text(json.dumps(cfg, indent=2))
    shutil.copytree(MLX_AD, RELEASE / "mlx")
    shutil.copy(ROOT / "MODEL_CARD.md", RELEASE / "README.md")
    shutil.copy(ROOT / "results.md", RELEASE / "results.md")
    print("staged", sorted(p.name for p in RELEASE.iterdir()))


def cmd_hf(a):
    from huggingface_hub import HfApi
    stage()
    api = HfApi()
    api.create_repo(a.repo, repo_type="model", private=False, exist_ok=True)
    api.upload_folder(repo_id=a.repo, folder_path=str(RELEASE), commit_message="Kaho-Karo LoRA adapter, mlx adapter, model card")
    print("https://huggingface.co/" + a.repo)


def cmd_kaggle(a):
    import kagglehub   # pip install kagglehub; token in ~/.kaggle/kaggle.json
    stage()
    kagglehub.model_upload(a.handle, str(RELEASE), license_name="Apache 2.0", version_notes="AutoScientist run 1")
    print("https://www.kaggle.com/models/" + "/".join(a.handle.split("/")[:2]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--run", default=RUN)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status"); sub.add_parser("fetch"); sub.add_parser("check-mlx")
    m = sub.add_parser("to-mlx"); m.add_argument("--prefix", default="language_model.model")
    sub.add_parser("stage")
    h = sub.add_parser("hf"); h.add_argument("--repo", required=True)
    k = sub.add_parser("kaggle"); k.add_argument("--handle", required=True)
    a = p.parse_args()
    {"status": cmd_status, "stage": lambda a: stage(), "fetch": cmd_fetch, "to-mlx": cmd_to_mlx, "check-mlx": cmd_check_mlx,
     "hf": cmd_hf, "kaggle": cmd_kaggle}[a.cmd](a)

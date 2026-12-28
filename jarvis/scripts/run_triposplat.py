"""Fixed-argument bridge to a separately installed TripoSplat checkout."""
import argparse, os, sys
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--input', required=True)
p.add_argument('--output', required=True)
p.add_argument('--count', type=int, choices=[32768, 65536, 131072, 262144], required=True)
p.add_argument('--format', choices=['ply', 'splat'], required=True)
a = p.parse_args()
repo = Path(os.environ['JARVIS_TS_REPO']).resolve()
sys.path.insert(0, str(repo))
from triposplat import TripoSplatPipeline
pipe = TripoSplatPipeline(
    ckpt_path=os.environ['JARVIS_TS_FLOW'],
    decoder_path=os.environ['JARVIS_TS_DECODER'],
    dinov3_path=os.environ['JARVIS_TS_DINO'],
    flux2_vae_encoder_path=os.environ['JARVIS_TS_VAE'],
    rmbg_path=os.environ['JARVIS_TS_RMBG'],
    device=os.environ.get('JARVIS_TS_DEVICE', 'cuda'),
)
gaussian, _ = pipe.run(a.input, num_gaussians=a.count, show_progress=True)
out = Path(a.output)
out.mkdir(parents=True, exist_ok=True)
if a.format == 'ply':
    gaussian.save_ply(str(out / 'output.ply'))
else:
    gaussian.save_splat(str(out / 'output.splat'))
print('TripoSplat inference completed')

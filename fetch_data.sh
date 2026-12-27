#!/usr/bin/env bash
# Downloads the seven CERES EBAF-TOA 4.2.1 files used by this project.
# Public, no login. Licence CC BY 4.0 (attribution: NASA-LaRC).
set -euo pipefail
BASE="https://g-eba899.6b7bd8.0ec8.data.globus.org/user_pub_work/obs4MIPs/NASA-LaRC/CERES-EBAF-4-2-1/mon"
VER="v20260220"
mkdir -p data && cd data
for v in rsdt rsut rlut rsutcs rlutcs rstcre rltcre; do
  f="${v}_mon_CERES-EBAF-4-2-1_NASA-GISS_gn_200003-202509.nc"
  echo "downloading $v"
  curl -fSL --retry 3 -o "$f" "$BASE/$v/gn/$VER/$f"
done
ls -l

#!/bin/bash
# All replacements are complete, hand-written ZeroLang instructions.
# Each uninstrumented comparison has a matching word list in check.py.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
here=benchmarks/sql/joins/profile
dir=${1:?supply a scratch directory}
mkdir -p "$dir"
bash engine/sql/join/source.sh --bounded > "$dir/files.hex"
# j778. Use the existing ^# shared row-group mode instead of +#.
sed 's/a05e40f9 600200f9/c06b84d2 600200f9/' "$dir/files.hex" > "$dir/groups.hex"
pack() {
  .tools/zero pack --file "$dir/$1.hex" --out "$dir/$1" --executable
}
for mode in files groups; do
  pack "$mode"
  # k1512, k2513, k2587 branch to the exit and child-entry probes.
  sed -e 's/b0be400000000000/9042410000000000/' \
      -e 's/9042010000000000/f043010000000000/g' \
      -e 's/a1deff54 a5020014 a80b80d2/a1deff54 a5020014 1c0f0014/' \
      -e '/^; k1506\./,$ {
        s/^82070014$/2b0b0014/
        /^4b1500f9$/ {
          n
          s/^000080d2$/e50a0014/
        }
      }' "$dir/$mode.hex" > "$dir/$mode-pc.hex"
  cat "$here/sample.hex" >> "$dir/$mode-pc.hex"
  sed '/^; k5368\./,$ {
    s/2a000094 05dfff17/1f2003d5 05dfff17/
    s/26000094 54fcff17/1f2003d5 54fcff17/
  }' "$dir/$mode-pc.hex" > "$dir/$mode-time.hex"
  pack "$mode-pc"
  pack "$mode-time"
done
# k1251. The length varint is already read and this is the Snappy path
# only. r8778 performs the same length check, then selects the existing
# single-table decoder. Both loops return via [sp+0xf0].
for mode in groups files; do
  sed '/^; 1244 raw Snappy block/,/^; 1253 next tag/s/^3f0009eb$/e7e1ff17/' \
    "$dir/$mode.hex" > "$dir/$mode-codec.hex"
  pack "$mode-codec"
done
# k5293. Route the filtered map path through the separate test loop.
sed -e 's/9042010000000000/1043010000000000/g' \
    -e 's/80030054 03000014 040080d2/80030054 4b000014 040080d2/' \
    "$dir/groups-codec.hex" > "$dir/masked.hex"
cat "$here/masked.hex" >> "$dir/masked.hex"
pack masked
sed -e 's/f043010000000000/0044010000000000/g' -e '/^; k5444\./,$d' \
    "$dir/groups-pc.hex" > "$dir/old-column.hex"
cat "$here/column.hex" >> "$dir/old-column.hex"
sed '/^; 1244 raw Snappy block/,/^; 1253 next tag/s/^3f0009eb$/e7e1ff17/' \
    "$dir/old-column.hex" > "$dir/new-column.hex"
pack old-column
pack new-column
# j927 and j957 redirect projection start and end. The previous gap
# between j876 and j896 accommodates all 19 words of the experiment.
{
  sed '/^; j872\./,$d' "$dir/groups-codec.hex"
  sed -n '/^; j872\./,+1p' "$dir/groups-codec.hex"
  echo ' c9fdff17'
  cat "$here/buffer.hex"
  sed -n '/^; j896\./,$p' "$dir/groups-codec.hex" | \
    sed 's/2b014491 ec030baa/2b014491 ceffff17/;s/82010bcb 07000014/82010bcb b3ffff17/'
} > "$dir/buffer.hex"
pack buffer
# j778, j1018..1022. At most two paths per worker use shared row
# groups. Otherwise keep the original whole-file claims. X11 is argc
# minus the 10 synthetic arguments. X1 is next defined at j787.
policy() {
  sed -e 's/c06b84d2 600200f9/f0000014 600200f9/' \
      -e '/^; j1004\./,/^; 0 lseek/ {
        /fe0741f8 c0035fd6 1f2003d5 1f2003d5/ {
          s/1f2003d5 1f2003d5/a05e40f9 c16b84d2/
          n
          s/1f2003d5 1f2003d5 1f2003d5 1f2003d5/7f4100f1 2090809a 0dffff17 1f2003d5/
        }
      }' "$dir/$1.hex" > "$dir/$2.hex"
  pack "$2"
}
policy groups-codec policy
policy buffer buffered-policy
# k5155..5161. On a masked row the fallback flags make LT and GT
# false. Avoid feeding the selected extrema through three dependent
# operations each. The signed 128-bit update is unchanged.
sed -e 's/5f0000f1 0e128a9a/5f0000f1 00124afa/' \
    -e 's/02128f9a 10129f9a df010aeb cab18a9a/0ab28a9a 5f0000f1 04124ffa 0fc28f9a/' \
    -e 's/5f000feb 4fc08f9a 0efe7f93/5f0000f1 10129f9a 0efe7f93/' \
    "$dir/buffered-policy.hex" > "$dir/compare.hex"
pack compare
# k5153..5164. Directly skip the arithmetic when the word containing
# the join match and validity is zero. Preserve the same 128-bit sum.
sed -e 's/108440f8 2100028b 5f0000f1 0e128a9a/108440f8 820100b4 2100028b 1f020aeb/' \
    -e 's/02128f9a 10129f9a df010aeb cab18a9a/0ab28a9a 1f020feb 0fc28f9a 0efe7f93/' \
    -e 's/5f000feb 4fc08f9a 0efe7f93 840010ab/840010ab a5000e9a 6b0500f1 a1fdff54/' \
    -e 's/a5000e9a 6b0500f1 41fdff54 c11301a9/03000014 6b0500f1 41fdff54 c11301a9/' \
    "$dir/buffered-policy.hex" > "$dir/skip.hex"
pack skip
{
  sed -e 's/9042010000000000/9043010000000000/g' \
      -e 's/80030054 03000014 040080d2/80030054 4b000014 040080d2/' \
      "$dir/buffered-policy.hex"
  sed 's/cef6ffb5 0e10a0d2/cef6ffb5 1d000014/' "$here/masked.hex"
  cat "$here/select.hex"
} > "$dir/sampled.hex"
pack sampled

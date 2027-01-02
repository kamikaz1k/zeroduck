#!/bin/bash
# Select complete hand-written source words. All transfers and lengths are
# literal hex. No instruction encoding or SQL handling occurs here.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
buffered=0
case ${1:-} in
  --external)
    (( $# == 1 ))
    exec bash ../external/source.sh ;;
  --adaptive)
    (( $# == 1 ))
    exec bash ../adaptive/source.sh ;;
  --sparse)
    # Apply literal word replacements to the pinned Text image. Verify
    # each old word before selecting the new one. The tail is raw ZeroLang.
    bash source.sh --text | awk '
      NR==FNR {
        if (!NF || $1==";") next
        if (NF!=5 || $2!=";" || $3!~/^[0-9]+$/ || $3 in before ||
            length($1)!=8 || length($4)!=8 || $1 $4 ~ /[^0-9a-f]/) exit 2
        before[$3]=$4; after[$3]=$1; next
      }
      {
        for(i=1;i<=NF;i++) {
          if(n in before) {
            if ($i!=before[n]) exit 2
            $i=after[n]; delete before[n]
          }
          printf "%s%s",$i,(n%4==3?"\n":" ")
          n++
        }
      }
      END {print "";if(n!=18551 || length(before))exit 2}
    ' compact/sparse.hex -
    cat compact/probe.hex
    exit ;;
  --text)
    bash source.sh --buffered | awk -f compact/copy.awk - compact/common.hex compact/shared.hex compact/zstd.hex compact/offsets.hex
    exit ;;
  --decoder)
    bash source.sh --buffered | awk -f compact/copy.awk - compact/decoder.hex
    exit ;;
  # Keep the unflagged historical composition pinned for archived audits.
  # The SQL launcher selects its current reader with an explicit flag.
  ""|--shared)
    bash source.sh --buffered | awk -f compact/copy.awk - compact/common.hex compact/shared.hex
    exit ;;
  --hash) dense=0; cat header.hex ;;
  --dense) dense=1; cat header-dense.hex ;;
  --reduce) dense=2; cat header-reduce.hex ;;
  --attribute) dense=3; cat header-attribute.hex ;;
  --bounded) dense=4; cat header-bounded.hex ;;
  --buffered) dense=4; buffered=1; cat header-bounded.hex ;;
  *) exit 2 ;;
esac
sed -n '/^; 0 lseek/,$p' ../reader.hex
sed -n '1,/^ ; s32\./p' ../frontend.hex
sed -n '/^; s32\./,/^; s416\./p' hooks.hex
sed -n '/^ ; s52\./,/^ ; s416\./p' ../frontend.hex
sed -n '/^; s416\./,/^; s532\./p' hooks.hex
sed -n '/^ ; s448\./,/^ ; s532\./p' ../frontend.hex
sed -n '/^; s532\./,/^; s1168\./p' hooks.hex
sed -n '/^ ; s556\./,/^ ; s1168\./p' ../frontend.hex
sed -n '/^; s1168\./,$p' hooks.hex
sed -n '/^ ; s1200\./,$p' ../frontend.hex
if (( buffered )); then
  # Use whole source ranges at their original addresses. No change to
  # the common SQL code, planner size, kernel base or ELF header.
  # Sections are half-open so comments stay with the words they describe.
  emit_join_range() {
    sed -n "/^; $2\\./,/^; $3\\./{ /^; $3\\./!p; }" "$1"
  }
  sed '/^; j776\./,$d' plan.hex
  emit_join_range buffered.hex j776 j876
  emit_join_range plan.hex j780 j876
  emit_join_range buffered.hex j876 j924
  emit_join_range plan.hex j896 j924
  emit_join_range buffered.hex j924 j956
  emit_join_range plan.hex j928 j956
  emit_join_range buffered.hex j956 j1016
  emit_join_range plan.hex j964 j1016
  emit_join_range buffered.hex j1016 k1251
else
  cat plan.hex
fi
if (( dense )); then
  sed -n '/^; 0 lseek/,/; 118 -> 852/p' ../../join-by.hex
  sed -n '/^; k119\./,/^; k1968\./p' dense.hex
  sed -n '/^; 128 V1 page/,/^; 1150 chunk validation/p' ../../join-by.hex
  sed -n '/^; k1150\./,/^; k1187\./p' empty.hex
  sed -n '/; 1159 previous end/,/; 1186 ->248/p' ../../join-by.hex
  sed -n '/^; k1187\./,/^; k5120\./p' empty.hex
  if (( buffered )); then
    sed -n '/^; 1191 address compact/,/; 1250 read length/p' ../../join-by.hex
    sed -n '/^; k1251\./,$p' buffered.hex
    sed -n '/^; 1253 next tag/,/; 1505 ->2172/p' ../../join-by.hex
  else
    sed -n '/^; 1191 address compact/,/; 1505 ->2172/p' ../../join-by.hex
  fi
else
  sed -n '/^; 0 lseek/,/; 1505 ->2172/p' ../../join-by.hex
fi
sed -n '/^; k1506\./,/^; k2968\./p' kernel.hex
if (( dense )); then
  sed -n '/^; 1520 prepend/,/^; 1968 initialize/p' ../../join-by.hex
  sed -n '/^; k1968\./,/^; k4789\./p' dense.hex
  sed -n '/^; 1980 route/,/^; 2968 map/p' ../../join-by.hex
else
  sed -n '/^; 1520 prepend/,/^; 2968 map/p' ../../join-by.hex
fi
sed -n '/^; k2968\./,/^; k4750\./p' kernel.hex
sed -n '/^; 3001 after/,/^; 4750 join/p' ../../join-by.hex
if (( dense )); then
  sed -n '/^; k4750\./,/^; k4789\./p' kernel.hex
  sed -n '/^; k4789\./,/^; k5016\./p' dense.hex
  if (( dense >= 2 )); then
    sed -n '/^; k4804\./,/^; k4893\./p' kernel.hex
    sed -n '/^; k4893\./,/^; k5016\./p' reduce.hex
  else
    sed -n '/^; k4804\./,$p' kernel.hex
  fi
else
  sed -n '/^; k4750\./,$p' kernel.hex
fi
sed -n '/^; 4896 Dimension/,$p' ../../join-by.hex
if (( dense )); then
  if (( dense == 4 )); then
    sed -n '/^; k5016\./,/^; k5040\./p' attribute.hex
    sed -n '/^; k5040\./,/^; k5200\./p' bounded.hex
    sed -n '/^; k5047\./,/^; k5136\./p' attribute.hex
    sed -n '/^; k5084\./,$p' dense.hex
  elif (( dense == 3 )); then
    sed -n '/^; k5016\./,/^; k5136\./p' attribute.hex
    sed -n '/^; k5084\./,$p' dense.hex
  elif (( dense == 2 )); then
    sed -n '/^; k5016\./,/^; k5136\./p' reduce.hex
    sed -n '/^; k5047\./,$p' dense.hex
  else
    sed -n '/^; k5016\./,$p' dense.hex
  fi
  sed -n '/^; k5120\./,$p' empty.hex
  if (( dense >= 3 )); then
    sed -n '/^; k5136\./,/^; k5192\./p' attribute.hex
    sed -n '/^; k5144\./,$p' reduce.hex
    if (( dense == 4 )); then
      sed -n '/^; k5192\./,/^; k5200\./p' attribute.hex
      sed -n '/^; k5200\./,/^; k5260\./p' bounded.hex
      sed -n '/^; k5216\./,/^; k5260\./p' attribute.hex
      sed -n '/^; k5260\./,$p' bounded.hex
    else
      sed -n '/^; k5192\./,$p' attribute.hex
    fi
  elif (( dense == 2 )); then
    sed -n '/^; k5136\./,$p' reduce.hex
  fi
fi

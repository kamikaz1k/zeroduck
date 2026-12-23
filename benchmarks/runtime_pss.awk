# Both readers have simple comm names. A worker may exit between stat and
# smaps_rollup. Only include complete, internally consistent observations.
BEGIN {
    for (i=1; i<ARGC; i++) {
        path=ARGV[i]
        if ((getline < path)>0 && ($1==parent || $4==parent)) {
            file="/proc/" $1 "/smaps_rollup"
            pss=-1
            anon=-1
            while ((getline < file)>0) {
                if ($1=="Pss:") pss=$2
                if ($1=="Pss_Anon:") anon=$2
            }
            close(file)
            if (pss>=anon && anon>=0) {
                total+=pss
                private+=anon
                count++
            }
        }
        close(path)
    }
    print total+0,private+0,count+0
    exit
}

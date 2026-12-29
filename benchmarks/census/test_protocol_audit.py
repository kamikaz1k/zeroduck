"""Damage saved copies in memory. The audit must not trust the headline."""
import json
import unittest
import protocol_audit as audit


def get(name):
    return json.loads((audit.RESULTS/(name+".json")).read_bytes())


class Evidence(unittest.TestCase):
    def test_initial_checks(self):
        report=audit.audit(partial=True)
        self.assertEqual(report["queries"],133)
        self.assertEqual(report["creation"]["bits_checked"],76_180_216)

    def test_charge_only_remote_operations(self):
        report=audit.audit(partial=True)
        for key in ("catalog_local","compactors_local","slots_local"):
            self.assertEqual(report[key]["operations_usd"],0)
        for key in ("catalog_remote","compactors_remote"):
            io=report[key]["traffic"]
            amount=((io["GET"]+io["HEAD"])*.36+io["PUT"]*4.5)/1e6
            self.assertGreater(amount,0)
            self.assertEqual(report[key]["operations_usd"],amount)

    def test_main_dashboard_has_unique_ids_and_handlers(self):
        import re
        from html.parser import HTMLParser
        class Page(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids=[]
            def handle_starttag(self,tag,attrs):
                name=dict(attrs).get('id')
                if name:self.ids.append(name)
        html=(audit.RESULTS.parents[1]/'movielens'/'index.html').read_text()
        page=Page()
        page.feed(html)
        page.close()
        self.assertEqual(len(page.ids),len(set(page.ids)))
        hooks=re.findall(r'^(?:async )?function\s+(\w+)\s*\(',html,re.M)
        self.assertTrue({'drawNetworkMix','drawGrowth','drawFileLayout','drawRoadmap'}<=set(hooks))
        self.assertEqual(len(hooks),len(set(hooks)))

    def test_dashboard_uses_recorded_measurements(self):
        from progress import check_saved
        source=(audit.RESULTS.parent/"movielens"/"status.json").read_bytes()
        self.assertGreater(check_saved(json.loads(source)),0)
        for fault in ("table","pair","prices","warm","estimate","evidence","slots","growth","placement","shapes","layouts"):
            with self.subTest(fault=fault):
                d=json.loads(source)
                r=d["roadmap"]
                if fault=="table":r["tables"].pop()
                if fault=="pair":r["parallel"].reverse()
                if fault=="prices":r["costPairs"][0].pop()
                if fault=="warm":r["prepared"]["n"]-=1
                if fault=="estimate":d["done"]=True;r["eta"]="tomorrow"
                if fault=="evidence":del r["evidence"]["2"]
                if fault=="slots":r["slots"]["rows"][1]["active"]+=1
                if fault=="growth":r["growth"][0]["updates"][1]["tx"]-=1
                if fault=="placement":r["placement"][0]["rx"]-=1
                if fault=="shapes":r["shapes"]["after"]["scratch_limit_tb"]*=10
                if fault=="layouts":r["layouts"][1]["crossover"]-=1
                with self.assertRaises(audit.Inconsistent):check_saved(d)

    def test_manifest_model_controls(self):
        for fault in ('missing','mislabeled','proof','counterexample'):
            with self.subTest(fault=fault):
                d=get('index_manifests')
                cases=d['conditions']
                if fault=='missing':cases.pop()
                if fault=='mislabeled':cases[-1]['name']=cases[1]['name']
                if fault=='proof':cases[0]['z3']='sat'
                if fault=='counterexample':cases[-1]['bitwuzla']='unsat'
                with self.assertRaises(audit.Inconsistent):audit.manifest_model(d)

    def test_regional_model_needs_all_controls(self):
        for fault in ('absent','wrong','control','duplicate'):
            with self.subTest(fault=fault):
                d=get('index_regions')
                rows=d['conditions']
                if fault=='absent':rows.pop(1)
                if fault=='wrong':rows[0]['z3']='sat'
                if fault=='control':rows[-1]['bitwuzla']='unsat'
                if fault=='duplicate':rows.append(rows[0])
                with self.assertRaises(audit.Inconsistent):audit.regional_model(d)

    def test_region_publication_and_detached_control(self):
        for fault in ('sealed','reuse','readback','pin','moved','selector','layout','probe'):
            with self.subTest(fault=fault):
                d=get('regional-smoke')
                case=d['updates'][1]
                if fault=='sealed':case['build']['lists']['sealed']=2
                if fault=='reuse':case['build']['lists']['reused']-=1
                if fault=='readback':
                    case['io']['detail']['list_region']['rx']-=1
                    case['io']['rx']-=1
                if fault=='pin':d['flat_control']['io']['detail']['part_root']={}
                if fault=='moved':case['probes'][-1]['proof']=d['probes'][-1]['proof']
                if fault=='selector':case['probes'][-1]['native']['proof']=case['old']['proof']
                if fault=='layout':del d['layout']
                if fault=='probe':d['probes'].pop()
                with self.assertRaises(audit.Inconsistent):
                    audit.scale_change(d,'smoke',regional=True)
        for fault in ('coverage','sealed','wrong','conversion','group'):
            with self.subTest(fault=fault):
                d=get('regional-r2')
                c=d['conversion']
                if fault=='coverage':c['lists']['reused']-=1
                if fault=='sealed':c['lists']['sealed']-=1
                if fault=='wrong':d['updates'][0]['probes'][0]['proof']='0'*64
                if fault=='conversion':c['io']['detail']['directory']={}
                if fault=='group':d['updates'][1]['lag']['groups']-=1
                with self.assertRaises(audit.Inconsistent):audit.stored_change(d,regional=True)
        for fault in ('answer','warm','parts'):
            with self.subTest(fault=fault):
                d=get('regional-movielens')
                if fault=='answer':d['cases'][2]['native']['answer']='0,NULL'
                if fault=='warm':d['cases'][1]['native_repeat']['index_gets']=1
                if fault=='parts':d['repack']['metrics']['sealed']-=1
                with self.assertRaises(audit.Inconsistent):audit.movie_checks(d,regional=True)

    def test_regional_capacity_and_partial_answers(self):
        # A self-consistent tally can still describe an impossible plan.
        for fault in ('refusal','header','count','payload','meter','partial','late'):
            with self.subTest(fault=fault):
                d=get('regional-quad')
                trial=d['updates'][-1]
                q=next(p for p in trial['probes'] if p['key']==-5)
                self.assertEqual(q['refused'],'selected region headers too large')
                if fault=='refusal':q['refused']=q['native']['refused']='index request budget exceeded'
                if fault=='header':trial['build']['lists']['region_bytes']=16_000_000
                if fault=='count':q['native']['count']=0
                if fault=='payload':q['native']['payload']=0
                if fault=='partial':q['partitions']=0
                if fault=='meter':
                    meter=q['native']['cold']
                    meter['rx']+=1
                    meter['detail']['part_root']['rx']+=1
                if fault=='late':
                    for meter in (q['cold'],q['native']['cold']):
                        meter['GET']+=1
                        meter['rx']+=1
                        meter['detail']['list_region']={'GET':1,'rx':1}
                with self.assertRaises(audit.Inconsistent):
                    audit.scale_change(d,'quad',regional=True)

    def test_native_scale_plans(self):
        for fault in ('missing','lag','wrong_group','empty','overspend','different_cost'):
            with self.subTest(fault=fault):
                d=get('change-smoke')
                trial=d['updates'][1]
                q=trial['probes'][0]
                plan=q['native']
                if fault=='missing':del q['native']
                if fault=='lag':trial['lag']['native']['lag']=False
                if fault=='wrong_group':plan['proof']=trial['old']['native']['proof']
                if fault=='empty':trial['probes'][1]['native']['groups']=1
                if fault=='overspend':plan['payload']+=1
                if fault=='different_cost':plan['cold']['rx']-=1
                with self.assertRaises(audit.Inconsistent):audit.scale_change(d,'smoke')

    def test_same_version_network_costs(self):
        def docs():
            return [get(k) for k in ('change-r2','regional-r2','flat-replay-r2','split-replay-r2')]
        rows=audit.layout_costs(*docs())
        self.assertEqual([r['crossover'] for r in rows],[14,5])
        for item in rows:
            f,r=item['flat'],item['split']
            n=item['crossover']
            def savings(k):return f['update']-r['update']-k*(r['cold']-f['cold'])
            self.assertGreater(savings(n-1),0)
            self.assertLessEqual(savings(n),0)
        for fault in ('replay','conversion','omission','narrow','cold','reads','outbound'):
            with self.subTest(fault=fault):
                flat,split,a,b=docs()
                case=b['updates'][0]
                if fault=='replay':case['build']['raw']-=1
                if fault=='conversion':b['conversion']['lists']['region_packed']+=1
                if fault=='omission':case['probes'].pop()
                if fault in ('narrow','cold'):
                    meter=case['probes'][0 if fault=='narrow' else -1]['cold']
                    meter['rx']+=1
                    meter['detail']['part_root']['rx']+=1
                if fault=='reads':
                    case['io']['HEAD']-=1
                    case['io']['detail']['directory']['HEAD']-=1
                if fault=='outbound':
                    case['io']['tx']-=1
                    case['io']['detail']['lists']['tx']-=1
                with self.assertRaises(audit.Inconsistent):audit.layout_costs(flat,split,a,b)

    def test_stored_change_boundaries(self):
        for fault in ('cost','root','lag','reuse','cold','unexpected_kind','wrong_key','missing'):
            with self.subTest(fault=fault):
                d=get('change-local')
                row=d['updates'][1]
                if fault=='cost':row['io']['tx']+=1
                if fault=='root':row['build']['root']+=1
                if fault=='lag':row['lag']['proof']=row['probes'][1]['proof']
                if fault=='reuse':row['build']['lists']['reused']+=1
                if fault=='cold':row['old']['cold']['GET']=0
                if fault=='unexpected_kind':row['io']['detail']['catalog']={}
                if fault=='wrong_key':row['probes'][0]['key']=-1
                if fault=='missing':row['probes'].pop()
                with self.assertRaises(audit.Inconsistent):audit.stored_change(d,local=True)

    def test_scale_changes(self):
        for fault in ("initial","regions","dropped","slot","retired","old","lag","warm","bytes","scratch","bound"):
            with self.subTest(fault=fault):
                d=get("change-edge")
                row=d["updates"][2]
                if fault=="initial":d["initial"]["lists"]["lists"]-=1
                if fault=="regions":row["build"]["lists"]["reused"]+=1
                if fault=="dropped":del row["probes"][0]
                if fault=="slot":row["probes"][0]["proof"]=d["probes"][0]["proof"]
                if fault=="retired":row["build"]["retired"]-=1
                if fault=="old":row["old"]["proof"]=row["probes"][0]["proof"]
                if fault=="lag":row["lag"]["groups"]=0
                if fault=="warm":row["probes"][0]["warm"]["GET"]=1
                if fault=="bytes":row["io"]["tx"]-=1
                if fault=="scratch":d["spill"]["permitted"]*=2
                if fault=="bound":row["probes"][0]["refused"]="decoded list budget"
                with self.assertRaises(audit.Inconsistent):
                    audit.scale_change(d,'edge')

    def test_pinned_query_results(self):
        for fault in ("key","sum","count","phase","version","units","duration","write","omitted_lag"):
            with self.subTest(fault=fault):
                d=get("native-r2")
                q=next(r for r in d["queries"] if r["case"]=="new" and r["phase"]=="first")
                p=q["paths"]["ZeroDuck native"]
                if fault=="key":q["key"]+=1
                if fault=="sum":q["total"]+=1
                if fault=="count":q["count"]=True
                if fault=="phase":q["phase"]="compaction"
                if fault=="version":q["sequence"]-=1
                if fault=="units":p["index_gets"]=1.0
                if fault=="duration":p["sql_ms"]=p["ms"]+1
                if fault=="write":p["PUT"]=1
                if fault=="omitted_lag":del d["lag"]
                with self.assertRaises(audit.Inconsistent):audit.queries(d,55)

    def test_competing_drafts(self):
        for fault in ("winner","reply","same_mask","loser","failed","staged","files",
                      "stale","miss","wrong_count","cost","partial","boolean_alias"):
            with self.subTest(fault=fault):
                d=get("compactors-r2")
                hit=d["queries"][3]
                miss=d["queries"][5]
                if fault=="winner":d["winner"]^=1
                if fault=="reply":d["replies"][0]="committed"
                if fault=="same_mask":d["losing_mask"]=d["mask"]
                if fault=="loser":d["loser_visible"]=True
                if fault=="failed":d["attempts"][1-d["winner"]]["failed"]=0
                if fault=="staged":d["staged"]=True
                if fault=="files":d["rebuilt"]=0
                if fault=="stale":hit["sequence"]=1
                if fault=="miss":miss["paths"]["ZeroDuck native"]["groups"]=1
                if fault=="wrong_count":hit["count"]-=1
                if fault=="cost":d["traffic"]["reader"]["PUT"]=1
                if fault=="partial":del hit["paths"]["DuckDB scan"]
                if fault=="boolean_alias":d["rebuilt"]=True
                with self.assertRaises(audit.Inconsistent):
                    audit.competing_drafts(d)

    def test_summary_scalar_types(self):
        for a,b in ((1,True),(3.0,3),({"partial":0},{"partial":False}),([1],[1.0]),((1,), (True,))):
            with self.subTest(a=a,b=b),self.assertRaises(audit.Inconsistent):
                audit.same(a,b,'type')

    def test_missing_or_wrong_snapshot(self):
        for fault in ("missing","stale","stale_sql","missing_reader","not_verified","changed_order","early_root",
                      "changed_time","warm_read","no_controls"):
            with self.subTest(fault=fault):
                d=get("overlap-local")
                r=d["trials"][1]
                if fault=="missing":d["trials"].pop()
                if fault=="stale":r["readers"][0]["sequence"]-=1
                if fault=="stale_sql":r["sql"][1]["sequence"]-=1
                if fault=="missing_reader":r["readers"].pop()
                if fault=="not_verified":r["publisher"]["build"]["verified_files"]=0
                if fault=="changed_order":r["overlap"]=False
                if fault=="early_root":r["prefetch"][1]["traffic"]["part_root"]={"GET":1}
                if fault=="changed_time":d["summary"]["p50"]=0
                if fault=="warm_read":r["sql"][1]["index"]={"page":{"GET":1}}
                if fault=="no_controls":del r["sql"][1]["indexed"]["sql"]["D"]
                with self.assertRaises(audit.Inconsistent):
                    audit.handoffs(d,4,0,local=True,paired=True)

    def test_ambiguous_commits(self):
        for fault in ("replay","false_confirm","absent","duplicate","gap","old_pin","fresh_claim","attempts"):
            with self.subTest(fault=fault):
                d=get("catalog-r2")
                decision=d["decisions"][1]
                if fault=="replay":decision["attempts"].append(["PUT",412])
                if fault=="false_confirm":decision.update(acknowledged=True,decision="confirmed")
                if fault=="absent":d["queries"][2]["total"]-=50
                if fault=="duplicate":d["queries"][6]["total"]+=10000
                if fault=="gap":d["hops"]-=1
                if fault=="old_pin":d["queries"][-1]["sequence"]=5
                if fault=="fresh_claim":d["queries"][3]["paths"]["ZeroDuck native"]["groups"]=0
                if fault=="attempts":
                    for v in d["traffic"].values():v["failed"]=0
                with self.assertRaises(audit.Inconsistent):audit.catalog_ack(d)

    def test_producer_clocks_and_controls(self):
        for fault in ("overlap","control","cpu","draft","groups","reused","name","files","scope"):
            with self.subTest(fault=fault):
                d=get("producer-recheck")
                r=d["trials"][0]
                if fault=="overlap":r["pipeline"]["reading_ns"]=r["close_ns"]
                if fault=="control":d["controls"][0]["pipeline"]["capture_wait_ns"]=1
                if fault=="cpu":r["host_cpu_ns"]=0
                if fault=="draft":r["draft_ns"]=r["producer_ns"]
                if fault=="groups":r["sql"][1]["groups"]+=1
                if fault=="reused":r["producer"]["dedup"]["HEAD"]-=1
                if fault=="name":d["shared_name"]=False
                if fault=="files":r["pipeline"]["files"]-=1
                if fault=="scope":d["isolated"]=False
                with self.assertRaises(audit.Inconsistent):audit.handoffs(d,6,6)

    def test_slot_limits_and_fairness(self):
        proof=get("worker-fixed")["builds"][0]["proof"]
        for fault in ("missing","capacity","negative","time","jobs","mode","proof","extra","schedule","moved"):
            with self.subTest(fault=fault):
                d=get("worker-slots-r2")
                r=d["builds"][2]
                meter=r["requests"]
                if fault=="missing":meter["calls"]["footer"]-=1
                if fault=="capacity":meter["peak"]=17
                if fault=="negative":meter["ns"]["head"]=-1
                if fault=="time":meter["ns"]["dictionary"]=17*r["elapsed_ns"]
                if fault=="jobs":d["builds"].pop()
                if fault=="mode":r["build"]["shared"]=False
                if fault=="proof":r["proof"]="partial"
                if fault=="extra":r["traffic"]["dictionary"]["GET"]+=1
                if fault=="schedule":d["orders"].reverse()
                if fault=="moved":
                    r["traffic"]["footer"]["GET"]-=1
                    r["traffic"]["dictionary"]["GET"]+=1
                with self.assertRaises(audit.Inconsistent):audit.slots(d,proof)

    def test_uninterrupted_blocks(self):
        proof=get("worker-fixed")["builds"][0]["proof"]
        for fault in ("timer","groups","order","layout","overlap","partial","wrong_mode","replay"):
            with self.subTest(fault=fault):
                d=get("worker-blocks-r2")
                x=d["blocks"][2]
                if fault=="timer":x["ns"]=sum(r["elapsed_ns"] for r in d["builds"][6:9])-1
                if fault=="groups":x["groups"]-=1
                if fault=="order":d["orders"][2]="BBB"
                if fault=="layout":d["builds"][6]["build"]["shared"]=False
                if fault=="overlap":d["builds"][5]["requests"]["peak"]=17
                if fault=="partial":d["blocks"].pop()
                if fault=="wrong_mode":x["mode"]="B"
                if fault=="replay":d["builds"][4]["proof"]="other"
                with self.assertRaises(audit.Inconsistent):audit.slots(d,proof,blocks=True)
        checked=audit.slots(get("worker-blocks-r2"),proof,blocks=True)
        for j,i in enumerate((2,3)):
            block=checked["blocks"][i]
            self.assertEqual(block["break_even_ms"]>block["mean_ms"],checked["pairs"][j]>0)
            self.assertAlmostEqual(block["seconds"],block["other_s"]+
                                   3*1529*block["mean_ms"]/1000/block["active"])
        # A slow block is valid evidence, including when it changes the decision.
        d=get("worker-blocks-r2")
        d["blocks"][2]["ns"]+=sum(x["ns"] for x in d["blocks"])
        result=audit.slots(d,proof,blocks=True)
        self.assertFalse(result["confirmed"])
        self.assertFalse(result["doubled"])

    def test_cold_inventory_and_current_read(self):
        for fault in ("delta","omit","io","released","entry","changed","skipped"):
            with self.subTest(fault=fault):
                d=get("inventory-r2")
                r=d["pairs"][1]
                if fault=="delta":d["delta"]["removed"]-=1
                if fault=="omit":r["pruned"]["inventory"]="0"*64
                if fault=="io":r["all"]["io"]["GET"]-=1
                if fault=="released":d["oracle"]["PUT"]=1
                if fault=="entry":d["history"]["checked_entries"]=0
                if fault=="changed":d["delta"]["inventory"]="1"*64
                if fault=="skipped":d["history"]["skipped"]+=1
                with self.assertRaises(audit.Inconsistent):audit.cold_inventory(d)
        for fault in ("older","admission","extra","answer","warm"):
            with self.subTest(fault=fault):
                d=get("prepared-head")
                if fault=="older":d["sequence"]-=1
                if fault=="admission":d["admission_detail"]["part_root"]["GET"]+=1
                if fault=="extra":d["admission_detail"]["dictionary"]={"GET":1}
                if fault=="answer":d["queries"][1]["total"]+=1
                if fault=="warm":d["queries"][-1]["paths"]["ZeroDuck native"]["index_gets"]+=1
                with self.assertRaises(audit.Inconsistent):audit.prepared_head(d,get("inventory-r2"))

    def test_real_sizes_use_the_same_snapshot_and_reject_one_byte_less(self):
        source=get("inventory-r2")
        shapes=audit.shape(get("shape-r2"),source)
        self.assertEqual(shapes["after"]["files_per_pb"],12_489_401)
        self.assertEqual(shapes["after"]["min_header_bytes_per_pb"],17_172_936)
        self.assertEqual(shapes["after"]["indexed_min_header_bytes_per_pb"],137_288_008)
        self.assertLess(shapes["before"]["scratch_limit_tb"],shapes["after"]["scratch_limit_tb"])
        for fault in ("inventory","histogram","byte","snapshot","scope","traffic","upload","rows","limit"):
            with self.subTest(fault=fault):
                d=get("shape-r2")
                if fault=="inventory":d["after"]["inventory"]="0"*64
                if fault=="histogram":d["before"]["record_sizes"][1][1]-=1
                if fault=="byte":d["after"]["rejected"]+=1
                if fault=="snapshot":d["before"]["sequence"]-=1
                if fault=="scope":d["scope"]="Full rebuild"
                if fault=="traffic":d["traffic"]["dictionary"]={"GET":1}
                if fault=="upload":d["traffic"]["metadata"]["PUT"]=1
                if fault=="rows":d["before"]["counts"][2]+=1
                if fault=="limit":d["limit"]*=2
                with self.assertRaises(audit.Inconsistent):audit.shape(d,source)

    def test_manifest_change_receipts(self):
        for fault in ("pin","delta","inventory","body","time","order"):
            with self.subTest(fault=fault):
                d=get("manifest-local")
                r=d["pairs"][3]
                if fault=="pin":d["pins"]["trim"]["versions"]-=1
                if fault=="delta":r["trim"]["delta"]["GET"]=0
                if fault=="inventory":r["usual"]["retained"]=1
                if fault=="body":r["usual"]["output"]="0"*64
                if fault=="time":d["paired_reduction_pct"]+=1
                if fault=="order":r["order"].reverse()
                with self.assertRaises(audit.Inconsistent):
                    audit.manifests(d,local=True)

    def test_rotated_locations(self):
        for fault in ("old","new","mask","lag","hops","warm","bootstrap","same_sum","store"):
            with self.subTest(fault=fault):
                d=get("manifest-r2")
                r=d["readers"]["trim"]
                if fault=="old":r["locations"]["old"]=181
                if fault=="new":r["locations"]["published"]=173
                if fault=="mask":r["locations"]["bootstrap"]-=1
                if fault=="lag":r["queries"][1]["paths"]["ZeroDuck shared"]["groups"]=0
                if fault=="hops":r["hops"]-=1
                if fault=="warm":r["queries"][4]["paths"]["ZeroDuck native"]["index_gets"]=1
                if fault=="bootstrap":r["queries"][-1]["sequence"]=1
                if fault=="same_sum":r["queries"][2]["count"]+=1
                if fault=="store":r["reader"]["PUT"]=1
                with self.assertRaises(audit.Inconsistent):audit.manifests(d,sql=True)

    def test_wrong_answer_or_cost(self):
        for fault in ("answer","expired","early_notice","failed","less_data","missing_query","wrong_price","shared_rows",
                      "start_too_late","wrong_text","impossible_timer"):
            with self.subTest(fault=fault):
                d=get("early-bursts-local")
                r=d["trials"][2]
                reader=r["readers"][1]
                q=reader["queries"][3]
                if fault=="answer":q["answer"]="0,NULL"
                if fault=="expired":r["retained"][0]["answer"]="0,NULL"
                if fault=="early_notice":reader["notified_ns"]=0
                if fault=="start_too_late":q["start_ns"]=r["publish_ns"]
                if fault=="wrong_text":q["key"]+=1
                if fault=="impossible_timer":q["planning_ns"]=q["ns"]
                if fault=="failed":q["failed"]="Rejected"
                if fault=="less_data":reader["traffic"]["query"]["rx"]-=1
                if fault=="missing_query":reader["queries"].pop()
                if fault=="wrong_price":r["projection"]["with_wait"]-=1
                if fault=="shared_rows":reader["traffic"]["query"]["joined"]=1
                with self.assertRaises(audit.Inconsistent):audit.bursts(d,local=True)

    def test_continuous_clock_and_limits(self):
        proof=get("worker-fixed")["builds"][0]["proof"]
        for fault in ("order","inputs","extra_fan","coverage","missing_file","wrong_digest","timing","omit_overhead"):
            with self.subTest(fault=fault):
                d=get("worker-continuous-r2")
                r=d["builds"][4]
                if fault=="order":d["blocks"][1]["workers"]=1
                if fault=="inputs":r["traffic"]["dictionary"]["GET"]-=1
                if fault=="extra_fan":r["build"]["fan"]+=1
                if fault=="coverage":r["build"]["distribution"][0]["groups"]-=1
                if fault=="missing_file":r["build"]["distribution"][0]["files"]-=1
                if fault=="wrong_digest":r["proof"]="foreign"
                if fault=="timing":r["serial_ns"]=r["elapsed_ns"]
                if fault=="omit_overhead":d["blocks"][1]["ns"]=sum(x["elapsed_ns"] for x in d["builds"][3:6])-1
                with self.assertRaises(audit.Inconsistent):audit.continuous(d,proof)

    def test_arrival_accounting(self):
        for fault in ("wrong_receipt","limit","illegal_jump","service","payload","rollup","missing_input"):
            with self.subTest(fault=fault):
                d=get("worker-arrivals-r2")
                proof=d["builds"][0]["proof"]
                wave=d["load"][2]
                job=wave["completed"][0]
                if fault=="wrong_receipt":job["proof"]="foreign"
                if fault=="limit":d["builds"][0]["build"]["fan"]+=1
                if fault=="illegal_jump":wave["queue"][1]=2
                if fault=="service":job["serial_s"]=job["wall_s"]
                if fault=="payload":job["io"]["rx"]-=1
                if fault=="rollup":wave["io"]["GET"]+=1
                if fault=="missing_input":
                    job["io"]["HEAD"]-=1
                    wave["completed"][1]["io"]["HEAD"]+=1
                with self.assertRaises(audit.Inconsistent):audit.arrivals(d,proof)

    def test_independent_aggregates(self):
        d=get("native-r2")
        next(x for x in d["queries"] if x["phase"]=="warm")["paths"]["ZeroDuck native"]["index_gets"]=1
        with self.assertRaisesRegex(audit.Inconsistent,"warm index"):
            audit.queries(d,55)
        d=get("read-protocol")
        d["gate"]["tests"][0].update(shift=50,change=100)
        with self.assertRaisesRegex(audit.Inconsistent,"investigation flag"):audit.guard(d)
        d=get("read-protocol")
        d["gate"]["tests"][0]["floor"]=999
        with self.assertRaisesRegex(audit.Inconsistent,"fast path comparison"):audit.guard(d)
        d=get("read-protocol")
        d["sql"]["cases"]["low"]["D"]["after"]["n"]-=1
        with self.assertRaisesRegex(audit.Inconsistent,"reference population"):audit.guard(d)
        d=get("worker-fixed")
        d["builds"][1]["proof"]="invalid"
        with self.assertRaisesRegex(audit.Inconsistent,"worker receipts"):audit.worker_rates(d)
        d=get("worker-arrivals")
        d["load"][-1]["rejected"]=0
        with self.assertRaisesRegex(audit.Inconsistent,"arrival accounting"):
            audit.arrivals(d,d["builds"][0]["proof"],local=True)
        d=get("index_creation")
        d["negative_control"]["condition"]="vc_mem_entry_0_0"
        with self.assertRaisesRegex(audit.Inconsistent,"wrong control target"):
            audit.creation(lambda k:d if k=="index_creation" else get(k))
        d=get("index_lineage")
        d["conditions"][1]["bitwuzla"]="sat"
        with self.assertRaisesRegex(audit.Inconsistent,"delta model outcome"):
            audit.creation(lambda k:d if k=="index_lineage" else get(k))
        d=get("index_catalog")
        d["conditions"][0]["z3"]="sat"
        with self.assertRaisesRegex(audit.Inconsistent,"catalog model outcome"):
            audit.creation(lambda k:d if k=="index_catalog" else get(k))
        d=get("index_publication")
        d["conditions"][0]["z3"]="sat"
        with self.assertRaisesRegex(audit.Inconsistent,"model result"):
            audit.creation(lambda k:d if k=="index_publication" else get(k))


if __name__=="__main__":unittest.main()

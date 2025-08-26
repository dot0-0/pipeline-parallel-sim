
from dataclasses import asdict
from .scheduler import DiscreteEventScheduler
def simulate(stages,microbatches,fwd_ms,bwd_ms,seed=None):
    sched=DiscreteEventScheduler(stages,microbatches,fwd_ms,bwd_ms,seed)
    g=sched.run("gpipe"); o=sched.run("1f1b")
    def summ(n,res): return {"policy":n,"makespan":res.makespan}
    return {"gpipe":summ("gpipe",g),"1f1b":summ("1f1b",o)}

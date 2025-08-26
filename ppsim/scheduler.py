
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
import heapq

@dataclass
class Event:
    stage: int; microbatch: int; kind: str; start: float; end: float

@dataclass
class ScheduleResult:
    events: List[Event]; makespan: float; utilization: List[float]; idle: List[float]

class DiscreteEventScheduler:
    def __init__(self, stages, microbatches, fwd_ms, bwd_ms, seed=None):
        self.p, self.m, self.f, self.b = stages, microbatches, fwd_ms, bwd_ms
    def run(self, policy="1f1b") -> ScheduleResult:
        ready_f=[[] for _ in range(self.p)]; ready_b=[[] for _ in range(self.p)]
        events=[]; busy=[False]*self.p; heap=[]; completed=0; total=2*self.p*self.m
        if self.m>0: ready_f[0].append(0)
        forward_done=False; pending_b=[]
        def try_schedule(s,now):
            if busy[s]: return False
            mb=None; kind=None
            if policy=="1f1b":
                if ready_b[s]: kind,mb="B",ready_b[s].pop(0)
                elif ready_f[s]: kind,mb="F",ready_f[s].pop(0)
            else:
                if not forward_done and ready_f[s]: kind,mb="F",ready_f[s].pop(0)
                elif forward_done and ready_b[s]: kind,mb="B",ready_b[s].pop(0)
            if kind is None: return False
            dur=self.f[s] if kind=="F" else self.b[s]; start=now; end=now+dur
            busy[s]=True; heapq.heappush(heap,(end,s,mb,kind,start))
            events.append(Event(s,mb,kind,start,end)); return True
        t=0.0
        while completed<total:
            if not heap:
                for s in range(self.p): try_schedule(s,t)
                if not heap: break
            end,s,mb,kind,start=heapq.heappop(heap); t=end; busy[s]=False; completed+=1
            if kind=="F":
                if s<self.p-1: ready_f[s+1].append(mb)
                else: (ready_b[s] if policy=="1f1b" else pending_b).append(mb)
                if s==0 and mb+1<self.m: ready_f[0].append(mb+1)
                if s==self.p-1 and mb==self.m-1: forward_done=True; ready_b[s]+=pending_b; pending_b.clear()
            else:
                if s>0: ready_b[s-1].append(mb)
            for ss in range(self.p): try_schedule(ss,t)
        makespan=max((e.end for e in events),default=0.0)
        busy_time=[0]*self.p
        for e in events: busy_time[e.stage]+=e.end-e.start
        util=[busy_time[i]/makespan if makespan>0 else 0 for i in range(self.p)]
        idle=[makespan-busy_time[i] for i in range(self.p)]
        return ScheduleResult(events,makespan,util,idle)

"""Estimated stage progress and local duration history; never a print action."""
from __future__ import annotations
import json
import math
import statistics
import time
from pathlib import Path
from .capture import atomic_write

STAGES={'prepare':(0,3),'references':(3,8),'material':(8,15),'planning':(15,30),
        'geometry':(30,55),'slice':(55,65),'spacing':(65,75),
        'paths_geometry':(75,87),'paths_restore':(87,95),'package':(95,99)}


class ProgressMessage(str):
    """String-compatible callback payload, so existing consumers keep working."""
    def __new__(cls,message,stage,fraction=0.):
        if stage not in STAGES or type(fraction) not in (int,float) or not math.isfinite(fraction) or not 0<=fraction<=1:
            raise ValueError('Invalid calculation stage progress.')
        obj=super().__new__(cls,message);obj.stage=stage;obj.fraction=fraction
        return obj


def stage_progress(callback,stage,message,fraction=0.):
    callback(ProgressMessage(message,stage,fraction))


class CalculationProgress:
    def __init__(self,storage,backend,triangles,*,started=None,clock=time.monotonic):
        self.clock=clock;self.started=clock() if started is None else started
        self.backend=backend;self.triangles=max(1,int(triangles));self.percent=0
        self.completed=False;self.phase='Preparando o cálculo…'
        self.completed_elapsed=None
        self.path=Path(storage)/'calculation_times.json';self.history=[]
        try:
            if self.path.stat().st_size<=65536:
                rows=json.loads(self.path.read_bytes())
                if isinstance(rows,list):
                    for row in rows[-40:]:
                        if (isinstance(row,dict) and row.get('backend') in ('continuous_layers','native_local','roof_bending')
                                and type(row.get('triangles')) is int and 0<row['triangles']<100000000
                                and type(row.get('seconds')) in (int,float) and math.isfinite(row['seconds'])
                                and 0<row['seconds']<=86400):
                            self.history.append({k:row[k] for k in ('backend','triangles','seconds')})
        except (OSError,ValueError):pass
        samples=[r['seconds']*math.sqrt(self.triangles/r['triangles']) for r in self.history
                 if r['backend']==backend and .25<=self.triangles/r['triangles']<=4]
        base=720. if backend=='continuous_layers' else 60.
        self.estimate=max(1.,statistics.median(samples[-7:])) if samples else max(30.,min(3600.,base*math.sqrt(self.triangles/225154)))
        self.estimate_source='local_history' if samples else 'initial_approximation'

    def update(self,message):
        self.phase=str(message)
        if isinstance(message,ProgressMessage):
            lo,hi=STAGES[message.stage]
            self.percent=max(self.percent,min(99,int(lo+(hi-lo)*message.fraction)))

    def state(self,*,job_id=None,cancelling=False):
        elapsed=int(self.completed_elapsed) if self.completed_elapsed is not None else max(0,int(self.clock()-self.started))
        remaining=max(0,math.ceil(self.estimate-elapsed))
        return {'job_id':job_id,'active':not self.completed,'completed':self.completed,
                'cancel_requested':cancelling,'phase':self.phase,'elapsed_seconds':elapsed,
                'percent':100 if self.completed else self.percent,'progress_is_estimated':True,
                'estimated_total_seconds':math.ceil(self.estimate),'estimate_source':self.estimate_source,
                'estimated_remaining_seconds':0 if self.completed else remaining if remaining else None,
                'estimate_exceeded':not self.completed and remaining==0}

    def finish(self):
        self.completed=True;self.percent=100;self.phase='Cálculo concluído.'
        elapsed=max(.001,self.clock()-self.started)
        self.completed_elapsed=elapsed
        self.history.append({'backend':self.backend,'triangles':self.triangles,'seconds':elapsed})
        try:atomic_write(self.path,json.dumps(self.history[-40:]).encode())
        except OSError:pass

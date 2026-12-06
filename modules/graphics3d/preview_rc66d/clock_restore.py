"""Opt-in trusted-host cache for the existing WorldClock/LivingDungeon checkpoint.
The canonical clock checkpoint remains authoritative. Its controller metadata is
trusted exactly as in the original WorldClock.load; this cache only speeds PEE restoration.
"""
from verified_restore import *
from living_dungeon import LivingDungeon,WorldClock
from world_clock import Controller

def load_clock(path,cache,key,cls=LivingDungeon):
    d=strict_json(Path(path).read_text());c=d['controller'].copy()
    if d['schema']!=1 or c.pop('schema')!=1:raise ValueError('schema')
    s,hit=restore(c.pop('snapshot'),cache,key)
    controller=Controller(s,**c)
    obj=cls.__new__(cls);obj.controller=controller;obj.__dict__.update(d['clock'])
    if (controller.pending or controller.started or controller.cursor!=0) and not obj.active:raise ValueError('checkpoint incoerente')
    return obj,hit

def save_clock(w,path,cache,key):
    w.save(path)
    # A crash between the two files is safe: the digest mismatch forces a replay.
    seal_live(w.controller.session,cache,key)

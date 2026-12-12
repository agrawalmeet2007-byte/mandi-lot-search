"""Measure materialised SQL results, including fetching every row of the page."""
import math
import platform
import sqlite3
from statistics import median
from time import perf_counter_ns
from contextlib import closing
from seed import connect,prepare
from search import query,page,indian

def main():
    prepare()
    secret=b'benchmark-only'
    with closing(connect()) as db:
        count=db.execute('SELECT count(*) FROM lots').fetchone()[0]
        print(f'{indian(count)} generated lots | SQLite {sqlite3.sqlite_version} | {platform.system()} {platform.machine()}')
        print('One connection, five warm-ups and 40 measured executions per case. SQL plus fetch. Limit 20.')
        second=page(db,{'sort':'price_asc'},secret)['next_cursor']
        cases={'Latest arrivals':{},'Second price page':{'sort':'price_asc','cursor':second},
               'State and price':{'state':'Punjab','sort':'price_asc'},
               'Crop and arrival':{'crop':'Chilli'},
               'All grower groups':{'q':'growers','sort':'price_asc'},
               'Two-word search':{'q':'Pusa Basmati'},
               'Search and state':{'q':'basmati','state':'Punjab','sort':'price_asc'}}
        passed=True
        for name,params in cases.items():
            sql,args,_=query(db,params,secret)
            plans=db.execute('EXPLAIN QUERY PLAN '+sql,args).fetchall()
            times=[]
            for i in range(45):
                start=perf_counter_ns()
                rows=db.execute(sql,args).fetchall()
                if not rows:
                    raise RuntimeError('Empty benchmark result')
                if i>=5:
                    times.append((perf_counter_ns()-start)/1e6)
            p95=sorted(times)[math.ceil(.95*len(times))-1]
            print(f'\n{name} | median {median(times):.2f} ms | p95 {p95:.2f} ms | max {max(times):.2f} ms')
            print(sql)
            for plan in plans:
                print('  '+plan[3])
            passed &= p95 < 100
        print('\nTarget: p95 < 100 ms for every case. '+('PASS' if passed else 'FAIL'))
        return 0 if passed else 1

if __name__=='__main__':
    raise SystemExit(main())

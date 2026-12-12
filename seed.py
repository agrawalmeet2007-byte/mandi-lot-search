"""Apply migrations and grow the catalogue to the requested total."""
import argparse
import random
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / 'mandi.sqlite3'
TARGET = 120000
# State, market, crop, variety and synthetic price range in rupees per quintal.
MARKETS = [
    ('Punjab','Amritsar','Rice','Basmati',3200,5100),
    ('Haryana','Karnal','Rice','Pusa Basmati',3100,4800),
    ('Maharashtra','Lasalgaon','Onion','Red Nashik',900,2900),
    ('Maharashtra','Akola','Soybean','Yellow',3800,5400),
    ('Madhya Pradesh','Sehore','Wheat','Sharbati',2700,4300),
    ('Gujarat','Unjha','Cumin','Bold',16000,26000),
    ('Karnataka','Byadgi','Chilli','Byadgi Dry',12000,23000),
    ('Telangana','Nizamabad','Turmeric','Finger',6500,11000),
    ('Rajasthan','Kota','Coriander','Eagle',5200,8500),
    ('Andhra Pradesh','Guntur','Chilli','Teja',11000,22000),
]
def connect(path=DATABASE):
    db = sqlite3.connect(path, timeout=60)
    db.row_factory = sqlite3.Row
    return db

def migrate(db):
    version = db.execute('PRAGMA user_version').fetchone()[0]
    files = sorted((ROOT/'migrations').glob('*.sql'))
    if version > len(files):
        raise ValueError('Database requires a newer application')
    for path in files[version:]:
        statement = ''
        for line in path.read_text().splitlines(True):
            statement += line
            if sqlite3.complete_statement(statement):
                db.execute(statement)
                statement = ''
        db.execute(f'PRAGMA user_version={int(path.name[:3])}')

def sample(i):
    rng = random.Random(i)
    state, market, crop, variety, low, high = rng.choice(MARKETS)
    producer = f'{market} Growers Group {rng.randint(1,45):02}'
    return (crop,variety,state,market,producer,rng.randrange(low,high,5)*100,
            rng.randint(5,120)*50, 1767225600+rng.randrange(330*24)*3600)

def prepare(path=DATABASE, target=TARGET):
    with closing(connect(path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        migrate(db)
        count, last = db.execute('SELECT count(*),coalesce(max(id),0) FROM lots').fetchone()
        if count < target:
            db.executemany('INSERT INTO lots(crop,variety,state,market,producer,price_paise,kg,arrived) VALUES(?,?,?,?,?,?,?,?)',
                           (sample(i) for i in range(last+1,last+1+target-count)))
            db.execute('ANALYZE')
        return max(count,target)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows',type=int,default=TARGET)
    parser.add_argument('--db',default=DATABASE)
    args = parser.parse_args()
    if args.rows < 0:
        parser.error('rows must be non-negative')
    print('Ready:', prepare(args.db,args.rows), 'lots')

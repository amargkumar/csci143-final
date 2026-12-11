import os
from sqlalchemy import create_engine, text

engine = create_engine(os.environ['DATABASE_URL'])
VOCAB = ['coronavirus','python','database','postgres','flask','docker','index',
         'tweet','message','search','query','vaccine','election','music','sports',
         'coffee','winter','mountain','ocean','coding','sql','server','cloud','data']

with engine.begin() as conn:
    print('loading users...')
    conn.execute(text(
        "INSERT INTO users (username) "
        "SELECT 'user'||g FROM generate_series(1,1000000) g ON CONFLICT DO NOTHING"))
    print('loading tweets (a few minutes)...')
    conn.execute(text("""
        INSERT INTO tweets (id_users, text, created_at)
        SELECT (random()*999999+1)::bigint,
               (:vocab)[floor(random()*:n)+1] || ' ' ||
               (:vocab)[floor(random()*:n)+1] || ' ' ||
               (:vocab)[floor(random()*:n)+1],
               now() - (random()*31536000)::int * interval '1 second'
        FROM generate_series(1,1000000) g
    """), {'vocab': VOCAB, 'n': len(VOCAB)})
    print('loading suggestion words...')
    conn.execute(text("INSERT INTO words(word) SELECT unnest(:v) ON CONFLICT DO NOTHING"),
                 {'v': VOCAB})
print('done')

import sqlite3
import csv
import json

### Initializes the database. Run this script once to create the sqlite db file.
if __name__ == "__main__":
    conn = sqlite3.connect("dashboard.db")
    cur = conn.cursor()


    # Create tables

    cur.execute("DROP TABLE IF EXISTS messages;")
    cur.execute("DROP TABLE IF EXISTS physicians;")
    cur.execute("DROP TABLE IF EXISTS compliance_policies;")
    cur.execute("DROP TABLE IF EXISTS compliance_policies_keywords;")
    cur.execute("""
    CREATE TABLE physicians (
        id INTEGER PRIMARY KEY,
        npi,
        first_name,
        last_name,
        specialty,
        state,
        consent_opt_in,
        preferred_channel
    );
    """)
    cur.execute("""
    CREATE TABLE messages (
        id INTEGER PRIMARY KEY,
        physician_id INTEGER NOT NULL,
        channel,
        direction,   
        timestamp,
        message_text,
        campaign_id,
        topic,
        compliance_tag,
        sentiment,
        delivery_status,
        response_latency_sec,
        compliance_policy_id,
        FOREIGN KEY (physician_id) REFERENCES physicians(id)
    );
    """)

    cur.execute("""
    CREATE TABLE compliance_policies (
        id PRIMARY KEY,
        name,
        action,   
        requires_append
    );
    """)

    cur.execute("""
    CREATE TABLE compliance_policies_keywords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        compliance_policy_id INTEGER,
        keyword,
        FOREIGN KEY (compliance_policy_id) REFERENCES compliance_policies(id)
    );
    """)


    # Populate tables

    with open('data/physicians.csv','r') as file:
        dr = csv.DictReader(file)
        to_db = [
            (i['physician_id'],i['npi'],i['first_name'],i['last_name'],i['specialty'],i['state'],i['consent_opt_in'],i['preferred_channel'])
            for i in dr
        ]
        cur.executemany(
            "INSERT INTO physicians (id,npi,first_name,last_name,specialty,state,consent_opt_in,preferred_channel) VALUES (?,?,?,?,?,?,?,?);",
            to_db
        )

    with open('data/messages.csv','r') as file:
        dr = csv.DictReader(file)
        to_db = [
            (i['message_id'],i['physician_id'],i['channel'],i['direction'],i['timestamp'],i['message_text'],i['campaign_id'],i['topic'],i['compliance_tag'],i['sentiment'],i['delivery_status'],i['response_latency_sec'])
            for i in dr
        ]
        cur.executemany(
            "INSERT INTO messages (id,physician_id,channel,direction,timestamp,message_text,campaign_id,topic,compliance_tag,sentiment,delivery_status,response_latency_sec) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            to_db
        )

    with open('data/compliance_policies.json', 'r') as file:
        data = json.load(file)
        to_db = []
        to_db_keywords = []
        for rule in data['rules']:
            to_db.append(
                (rule['id'], rule['name'], rule.get('action', None), rule.get('requires_append', None))
            )

            for keyword in rule['keywords_any']:
                to_db_keywords.append(
                    (rule['id'], keyword)
                )
        cur.executemany("""
            INSERT INTO compliance_policies (id, name, action, requires_append)
            VALUES (?, ?, ?, ?)
        """, to_db)
        cur.executemany("""
            INSERT INTO compliance_policies_keywords (compliance_policy_id, keyword)
            VALUES (?, ?)
        """, to_db_keywords)
    
    conn.commit()
    conn.close()

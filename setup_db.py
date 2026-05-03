"""
Database Setup Script - Creates 'about' table and inserts seed data
Run: python setup_db.py
"""

import psycopg2

# ─── APNI SETTINGS ─────────────────────────────────────────
DB_HOST     = "localhost"
DB_PORT     = "5432"
DB_NAME     = "cms_db"
DB_USER     = "postgres"
DB_PASSWORD = "postgrespass"   # ← apna password yahan likho
# ───────────────────────────────────────────────────────────

def setup():
    print("\n" + "="*50)
    print("   DATABASE SETUP")
    print("="*50)

    try:
        conn = psycopg2.connect(
            host=DB_HOST, port=DB_PORT,
            dbname=DB_NAME, user=DB_USER,
            password=DB_PASSWORD
        )
        conn.autocommit = False
        cur = conn.cursor()
        print("\n✅ Connected to database.\n")

        # Step 1: Create table
        print("[1] Creating 'about' table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS about (
                id           SERIAL PRIMARY KEY,
                company_name VARCHAR(255) NOT NULL,
                headline     VARCHAR(500) NOT NULL,
                description  TEXT NOT NULL,
                mission      TEXT NOT NULL,
                vision       TEXT NOT NULL,
                image_url    TEXT,
                updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        print("    ✅ Table created.")

        # Step 2: Create trigger function
        print("[2] Creating auto-update trigger...")
        cur.execute("""
            CREATE OR REPLACE FUNCTION update_updated_at_column()
            RETURNS TRIGGER AS $$
            BEGIN
                NEW.updated_at = CURRENT_TIMESTAMP;
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
        """)

        cur.execute("""
            DROP TRIGGER IF EXISTS set_updated_at ON about;
        """)

        cur.execute("""
            CREATE TRIGGER set_updated_at
            BEFORE UPDATE ON about
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
        """)
        print("    ✅ Trigger created.")

        # Step 3: Check if data already exists
        print("[3] Checking for existing data...")
        cur.execute("SELECT COUNT(*) FROM about;")
        count = cur.fetchone()[0]

        if count == 0:
            print("    Table is empty — inserting seed data...")
            cur.execute("""
                INSERT INTO about (company_name, headline, description, mission, vision, image_url)
                VALUES (%s, %s, %s, %s, %s, %s);
            """, (
                "TechVision Inc.",
                "Building Tomorrow's Solutions Today",
                "TechVision Inc. is a leading technology company founded in 2015, dedicated to crafting innovative digital solutions. With a team of over 200 passionate professionals, we have served more than 500 clients globally, helping them transform their ideas into powerful digital products.",
                "To empower businesses of all sizes with cutting-edge technology solutions that drive growth, efficiency, and lasting impact in the digital age.",
                "To be the most trusted technology partner globally — where innovation meets integrity, and every solution we build creates meaningful change in the world.",
                "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80"
            ))
            print("    ✅ Seed data inserted.")
        else:
            print(f"    ⚠️  Data already exists ({count} row). Skipping seed.")

        conn.commit()
        cur.close()
        conn.close()

        print("\n" + "="*50)
        print("   SETUP COMPLETE ✅")
        print("   Now run: python app.py")
        print("="*50 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    setup()
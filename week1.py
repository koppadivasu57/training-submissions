r"""
Complete Data Engineering Solutions
Dataset: C:\Users\vasu\python-practice\week_one\dataset.csv
"""

import csv
import json
import sqlite3
import os
from collections import Counter

print("=" * 80)
print("DATA ENGINEERING SOLUTIONS")
print("=" * 80)

# Dataset path
DATASET_PATH = r"C:\Users\vasu\python-practice\week_one\dataset.csv"

# ============================================================================
# PROBLEM 1: Parse CSV File
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 1: Parse CSV File")
print("=" * 80)

def parse_csv(file_path):
    """Parse CSV file and return list of dictionaries"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
        return data
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

# Execute
print(f"\nParsing: {DATASET_PATH}")
csv_data = parse_csv(DATASET_PATH)

if csv_data and len(csv_data) > 0:
    print(f"Successfully parsed {len(csv_data)} rows")
    print(f"\nColumns found: {list(csv_data[0].keys())}")
    print(f"\nFirst 3 rows (showing first 5 columns):")
    for i, row in enumerate(csv_data[:3], 1):
        print(f"\nRow {i}:")
        for key, value in list(row.items())[:5]:  # Show first 5 columns only
            print(f"  {key}: {value}")
else:
    print("Failed to parse CSV or file is empty")
    exit()


# ============================================================================
# PROBLEM 2: SQL Query to Select All Rows
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 2: SQL Select All Rows")
print("=" * 80)

# Create SQLite database from CSV
conn = sqlite3.connect('customer_data.db')
cursor = conn.cursor()

# Create table dynamically based on CSV columns
columns = list(csv_data[0].keys())
# Clean column names: replace special chars with underscores, remove leading/trailing whitespace
clean_columns = []
for col in columns:
    clean_col = col.strip().replace(' ', '_').replace('-', '_').replace('/', '_').replace(':', '_').replace('\\', '_')
    # Remove any remaining non-alphanumeric chars except underscore
    clean_col = ''.join(c if c.isalnum() or c == '_' else '_' for c in clean_col)
    clean_columns.append(clean_col)

column_defs = ', '.join([f'"{col}" TEXT' for col in clean_columns])

cursor.execute(f'DROP TABLE IF EXISTS customers')
cursor.execute(f'CREATE TABLE customers ({column_defs})')

# Insert all data
placeholders = ', '.join(['?' for _ in columns])
for row in csv_data:
    values = [row[col] for col in columns]
    cursor.execute(f'INSERT INTO customers VALUES ({placeholders})', values)

conn.commit()

# Execute SELECT ALL
print("\nSQL Query: SELECT * FROM customers LIMIT 5;\n")
cursor.execute('SELECT * FROM customers LIMIT 5')
rows = cursor.fetchall()

print(f"Total rows in database: {len(csv_data)}")
print(f"\nShowing first 5 rows (first 5 columns):")
# Print column headers
header = ' | '.join([col[:15] for col in clean_columns[:5]])
print(header)
print("-" * len(header))
# Print rows
for row in rows:
    row_data = ' | '.join([str(row[i])[:15] for i in range(min(5, len(row)))])
    print(row_data)

conn.close()


# ============================================================================
# PROBLEM 3: ETL - Transform CSV to JSON and Load to Database
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 3: ETL - CSV to JSON to Database")
print("=" * 80)

def etl_csv_to_json_to_db(csv_data, columns, output_json, db_file):
    """Extract from CSV, Transform to JSON format, Load to database"""
    
    # Find column indices dynamically
    def find_col(keywords):
        for col in columns:
            if any(kw.lower() in col.lower() for kw in keywords):
                return col
        return None
    
    id_col = find_col(['ID', 'id'])
    gender_col = find_col(['Gender', 'gender'])
    age_col = find_col(['Age', 'age'])
    income_col = find_col(['income', 'Income'])
    edu_col = find_col(['education', 'Education'])
    family_col = find_col(['family', 'Family', 'status'])
    car_col = find_col(['car', 'Car'])
    property_col = find_col(['property', 'Property'])
    target_col = find_col(['target', 'Target'])
    
    print(f"\n[EXTRACT] Using {len(csv_data)} records from CSV")
    
    # TRANSFORM
    print("\n[TRANSFORM] Transforming data...")
    transformed_data = []
    
    for record in csv_data[:100]:  # Using first 100 for demo
        try:
            transformed_record = {
                'customer_id': record.get(id_col, 'N/A'),
                'gender': 'Male' if record.get(gender_col, '') == '1' else 'Female',
                'age': float(record.get(age_col, 0)) if age_col else 0,
                'income': float(record.get(income_col, 0)) if income_col else 0,
                'education': record.get(edu_col, 'N/A') if edu_col else 'N/A',
                'family_status': record.get(family_col, 'N/A') if family_col else 'N/A',
                'owns_car': record.get(car_col, '0') == '1' if car_col else False,
                'owns_property': record.get(property_col, '0') == '1' if property_col else False,
                'target': int(record.get(target_col, 0)) if target_col else 0
            }
            transformed_data.append(transformed_record)
        except Exception as e:
            continue
    
    print(f"Transformed {len(transformed_data)} records")
    
    # Save as JSON
    with open(output_json, 'w') as f:
        json.dump(transformed_data, f, indent=2)
    print(f"Saved transformed data to {output_json}")
    
    # LOAD
    print("\n[LOAD] Loading into database...")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute('DROP TABLE IF EXISTS customers_transformed')
    cursor.execute('''
        CREATE TABLE customers_transformed (
            customer_id TEXT PRIMARY KEY,
            gender TEXT,
            age REAL,
            income REAL,
            education TEXT,
            family_status TEXT,
            owns_car INTEGER,
            owns_property INTEGER,
            target INTEGER
        )
    ''')
    
    for record in transformed_data:
        try:
            # Ensure all values are proper types, not lists
            cid = str(record['customer_id']) if record['customer_id'] else 'N/A'
            
            cursor.execute('''
                INSERT OR REPLACE INTO customers_transformed 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                cid,
                str(record['gender']),
                float(record['age']),
                float(record['income']),
                str(record['education']),
                str(record['family_status']),
                1 if record['owns_car'] else 0,
                1 if record['owns_property'] else 0,
                int(record['target'])
            ))
        except Exception as e:
            print(f"Skipping record due to error: {e}")
            continue
    
    conn.commit()
    print(f"Successfully loaded {len(transformed_data)} records")
    
    # Verify
    cursor.execute('SELECT * FROM customers_transformed LIMIT 3')
    print("\nVerification - Sample data in database:")
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Gender: {row[1]}, Age: {row[2]:.1f}, Income: ${row[3]:.2f}")
    
    conn.close()

# Execute
etl_csv_to_json_to_db(csv_data, columns, 'transformed_customers.json', 'customer_data.db')


# ============================================================================
# PROBLEM 4: SQL with JOIN and GROUP BY
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 4: SQL with JOIN and GROUP BY")
print("=" * 80)

conn = sqlite3.connect('customer_data.db')
cursor = conn.cursor()

# Create a related table - customer segments
cursor.execute('DROP TABLE IF EXISTS customer_segments')
cursor.execute('''
    CREATE TABLE customer_segments (
        segment_id INTEGER PRIMARY KEY,
        segment_name TEXT,
        min_income REAL,
        max_income REAL
    )
''')

segments = [
    (1, 'Low Income', 0, 100000),
    (2, 'Middle Income', 100000, 250000),
    (3, 'High Income', 250000, 999999999)
]
cursor.executemany('INSERT INTO customer_segments VALUES (?, ?, ?, ?)', segments)
conn.commit()

# First check what columns actually exist
cursor.execute("PRAGMA table_info(customers)")
actual_columns = [row[1] for row in cursor.fetchall()]
print(f"\nActual columns in table: {actual_columns[:10]}...")  # Show first 10

# Find the right column names (handle cleaned names)
income_col = next((col for col in actual_columns if 'income' in col.lower()), actual_columns[11] if len(actual_columns) > 11 else actual_columns[0])
age_col = next((col for col in actual_columns if 'age' in col.lower()), actual_columns[10] if len(actual_columns) > 10 else actual_columns[0])
edu_col = next((col for col in actual_columns if 'education' in col.lower()), actual_columns[5] if len(actual_columns) > 5 else actual_columns[0])
target_col = next((col for col in actual_columns if 'target' in col.lower()), actual_columns[-1])

print(f"Using columns - Income: {income_col}, Age: {age_col}, Education: {edu_col}, Target: {target_col}")

# Complex JOIN and GROUP BY query with dynamic column names
query = f"""
SELECT 
    cs.segment_name,
    c."{edu_col}",
    COUNT(*) AS customer_count,
    AVG(CAST(c."{age_col}" AS REAL)) AS avg_age,
    AVG(CAST(c."{income_col}" AS REAL)) AS avg_income,
    SUM(CASE WHEN c."{target_col}" = '1' THEN 1 ELSE 0 END) AS target_customers,
    ROUND(SUM(CASE WHEN c."{target_col}" = '1' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS target_percentage
FROM customers c
JOIN customer_segments cs ON CAST(c."{income_col}" AS REAL) >= cs.min_income 
                           AND CAST(c."{income_col}" AS REAL) < cs.max_income
GROUP BY cs.segment_name, c."{edu_col}"
HAVING customer_count > 3
ORDER BY cs.segment_name, customer_count DESC
"""

print("\nComplex SQL Query with JOIN and GROUP BY:")
print(query)

print("\nResults:")
print(f"{'Segment':<15} {'Education':<30} {'Count':<8} {'Avg Age':<10} {'Avg Income':<12} {'Target %':<10}")
print("-" * 95)

cursor.execute(query)
for row in cursor.fetchall():
    segment, edu, count, age, income, target, pct = row
    print(f"{segment:<15} {edu:<30} {count:<8} {age:<10.1f} ${income:<11.0f} {pct:<10.1f}%")

conn.close()


# ============================================================================
# PROBLEM 5: Word Frequency Counter (from text columns)
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 5: Word Frequency Analysis (PySpark simulation)")
print("=" * 80)

def analyze_text_frequency(csv_data, columns):
    """Analyze word frequency from text columns in dataset"""
    word_counter = Counter()
    
    # Find text columns
    text_columns = [col for col in columns if any(kw in col.lower() for kw in ['occupation', 'education', 'income', 'family', 'housing', 'type', 'status'])]
    
    print(f"\nAnalyzing text columns: {text_columns[:5]}...")
    
    for record in csv_data:
        for col in text_columns:
            text = record.get(col, '')
            # Split and clean words
            words = text.lower().replace('/', ' ').replace('_', ' ').split()
            word_counter.update(words)
    
    return word_counter

# Analyze
word_freq = analyze_text_frequency(csv_data, columns)

print("\nTop 15 Most Frequent Terms:")
print(f"{'Term':<30} {'Frequency':<10}")
print("-" * 40)
for word, count in word_freq.most_common(15):
    print(f"{word:<30} {count:<10}")

print("\n[INFO] In actual PySpark, this would process large text files:")
print("""
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col

spark = SparkSession.builder.appName("WordCount").getOrCreate()
df = spark.read.csv("dataset.csv", header=True)
word_counts = df.select(explode(split(lower(col("column")), " ")).alias("word")) \\
    .groupBy("word").count().orderBy("count", ascending=False)
""")


# ============================================================================
# PROBLEM 6: Star Schema Design for Customer Credit Dataset
# ============================================================================
print("\n" + "=" * 80)
print("PROBLEM 6: Star Schema for Customer Credit Dataset")
print("=" * 80)

conn = sqlite3.connect('credit_star_schema.db')
cursor = conn.cursor()

print("\nCreating Star Schema...")

# FACT TABLE - Customer Applications
cursor.execute('DROP TABLE IF EXISTS fact_applications')
cursor.execute('''
    CREATE TABLE fact_applications (
        application_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT,
        date_id INTEGER,
        demographic_id INTEGER,
        employment_id INTEGER,
        account_length INTEGER,
        total_income REAL,
        target INTEGER
    )
''')

# DIMENSION: Customer Demographics
cursor.execute('DROP TABLE IF EXISTS dim_demographics')
cursor.execute('''
    CREATE TABLE dim_demographics (
        demographic_id INTEGER PRIMARY KEY AUTOINCREMENT,
        gender TEXT,
        age_group TEXT,
        family_status TEXT,
        num_children INTEGER,
        num_family INTEGER
    )
''')

# DIMENSION: Employment Info
cursor.execute('DROP TABLE IF EXISTS dim_employment')
cursor.execute('''
    CREATE TABLE dim_employment (
        employment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        income_type TEXT,
        occupation_type TEXT,
        education_type TEXT,
        years_employed REAL,
        is_unemployed INTEGER
    )
''')

# DIMENSION: Date
cursor.execute('DROP TABLE IF EXISTS dim_date')
cursor.execute('''
    CREATE TABLE dim_date (
        date_id INTEGER PRIMARY KEY,
        full_date TEXT,
        year INTEGER,
        month INTEGER,
        quarter INTEGER
    )
''')

# Find column mappings dynamically
def get_col_value(record, keywords, default=''):
    for col in columns:
        if any(kw.lower() in col.lower() for kw in keywords):
            return record.get(col, default)
    return default

# Insert sample data from CSV
print("\nPopulating star schema with sample data...")

# Demographics
demo_map = {}
for i, record in enumerate(csv_data[:50], 1):
    try:
        age_val = float(get_col_value(record, ['age'], '0'))
        age_group = 'Young' if age_val < 30 else 'Middle' if age_val < 50 else 'Senior'
        
        cursor.execute('''
            INSERT INTO dim_demographics 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (i, 
              'Male' if get_col_value(record, ['gender'], '0') == '1' else 'Female',
              age_group,
              get_col_value(record, ['family', 'status'], 'Unknown'),
              int(get_col_value(record, ['children'], '0')),
              int(get_col_value(record, ['num_family'], '0'))))
        demo_map[get_col_value(record, ['id', 'ID'])] = i
    except:
        continue

# Employment
emp_map = {}
for i, record in enumerate(csv_data[:50], 1):
    try:
        cursor.execute('''
            INSERT INTO dim_employment 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (i,
              get_col_value(record, ['income_type'], 'Unknown'),
              get_col_value(record, ['occupation'], 'Unknown'),
              get_col_value(record, ['education'], 'Unknown'),
              float(get_col_value(record, ['years_employed', 'employed'], '0')),
              int(get_col_value(record, ['unemployed'], '0'))))
        emp_map[get_col_value(record, ['id', 'ID'])] = i
    except:
        continue

# Fact table
for record in csv_data[:50]:
    try:
        rec_id = get_col_value(record, ['id', 'ID'])
        cursor.execute('''
            INSERT INTO fact_applications 
            VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)
        ''', (rec_id,
              20240101,
              demo_map.get(rec_id, 1),
              emp_map.get(rec_id, 1),
              int(get_col_value(record, ['account', 'length'], '0')),
              float(get_col_value(record, ['income', 'total'], '0')),
              int(get_col_value(record, ['target'], '0'))))
    except:
        continue

conn.commit()

print("\nStar Schema created successfully!")
print("\n" + "=" * 80)
print("STAR SCHEMA STRUCTURE")
print("=" * 80)
print("""
FACT TABLE: fact_applications
  - application_id (PK)
  - customer_id
  - date_id (FK) → dim_date
  - demographic_id (FK) → dim_demographics
  - employment_id (FK) → dim_employment
  - account_length, total_income, target

DIMENSION TABLES:
  1. dim_demographics (age_group, gender, family_status, num_children)
  2. dim_employment (income_type, occupation, education, years_employed)
  3. dim_date (date hierarchy for temporal analysis)
""")

# Analytical query
print("\nSample Analytical Query - Target Rate by Demographics:")
query = """
SELECT 
    d.age_group,
    d.gender,
    COUNT(*) AS total_applications,
    SUM(f.target) AS approved,
    ROUND(AVG(f.target) * 100, 2) AS approval_rate,
    AVG(f.total_income) AS avg_income
FROM fact_applications f
JOIN dim_demographics d ON f.demographic_id = d.demographic_id
GROUP BY d.age_group, d.gender
ORDER BY approval_rate DESC
"""

cursor.execute(query)
print(f"\n{'Age Group':<12} {'Gender':<10} {'Total':<8} {'Approved':<10} {'Rate %':<10} {'Avg Income':<12}")
print("-" * 70)
for row in cursor.fetchall():
    print(f"{row[0]:<12} {row[1]:<10} {row[2]:<8} {row[3]:<10} {row[4]:<10.1f} ${row[5]:<11.0f}")

conn.close()


# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("EXECUTION COMPLETE!")
print("=" * 80)
print("\nGenerated files:")
print("  - customer_data.db (SQLite with original data)")
print("  - transformed_customers.json (ETL output)")
print("  - credit_star_schema.db (Star schema database)")
print("\nAll 6 problems executed successfully!")
print("=" * 80)
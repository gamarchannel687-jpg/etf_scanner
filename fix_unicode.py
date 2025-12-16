import os

# Fix Unicode in scanner.py
scanner_file = "C:/Users/pawan/etf_scanner/src/scanner.py"

with open(scanner_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace ₹ with Rs
content = content.replace('₹', 'Rs')

with open(scanner_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed Unicode issue in scanner.py")

# Also fix dashboard.py
dashboard_file = "C:/Users/pawan/etf_scanner/src/dashboard.py"
if os.path.exists(dashboard_file):
    with open(dashboard_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace('₹', 'Rs')
    
    with open(dashboard_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fixed Unicode issue in dashboard.py")

print("\nNow run:")
print("python src/scanner.py")
import os

# Fix scanner.py syntax errors
scanner_file = "C:/Users/pawan/etf_scanner/src/scanner.py"

with open(scanner_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Line 391-394 fix
old_lines_391 = '''print(f"{row['symbol']:15} | {row['action']:4} | Entry: Rs{row['entry_price']:7.2f} | "
      f"Target: Rs{row['target_price']:7.2f} (+{((row['target_price']/row['entry_price'])-1)*100:.1f}%) | "
      f"SL: Rs{row['stop_loss']:7.2f} | Conf: {row['confidence']:.0f}%")'''

new_lines_391 = '''symbol = row['symbol']
action = row['action']
entry = row['entry_price']
target = row['target_price']
stop_loss = row['stop_loss']
confidence = row['confidence']
percent_gain = ((target/entry)-1)*100 if entry > 0 else 0

print(f"{symbol:15} | {action:4} | Entry: Rs{entry:7.2f} | "
      f"Target: Rs{target:7.2f} (+{percent_gain:.1f}%) | "
      f"SL: Rs{stop_loss:7.2f} | Conf: {confidence:.0f}%")'''

# Line 447-452 fix  
old_lines_447 = '''f.write(f"{row['symbol']:15} | {row['action']:4} | "
       f"Entry: Rs{row['entry_price']:7.2f} | "
       f"Target: Rs{row['target_price']:7.2f} | "
       f"SL: Rs{row['stop_loss']:7.2f} | "
       f"Conf: {row['confidence']:5.0f}% | "
       f"Strategy: {row['strategy']}\\n")'''

new_lines_447 = '''symbol = row['symbol']
action = row['action']
entry = row['entry_price']
target = row['target_price']
stop_loss = row['stop_loss']
confidence = row['confidence']
strategy = row['strategy']

f.write(f"{symbol:15} | {action:4} | "
       f"Entry: Rs{entry:7.2f} | "
       f"Target: Rs{target:7.2f} | "
       f"SL: Rs{stop_loss:7.2f} | "
       f"Conf: {confidence:5.0f}% | "
       f"Strategy: {strategy}\\n")'''

# Apply fixes
content = content.replace(old_lines_391, new_lines_391)
content = content.replace(old_lines_447, new_lines_447)

with open(scanner_file, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Fixed syntax errors in scanner.py")
print("\nNow run: python src/scanner.py")
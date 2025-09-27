# Save this file as battery_monitor.py

import time
from picrawler import power

# --- Configuration ---
# These values are for a typical 2S LiPo battery pack (2 cells).
# 4.2V per cell when full, 3.5V per cell when empty (safe level).
MAX_VOLTAGE = 8.4  # Voltage when batteries are 100% full
MIN_VOLTAGE = 7.0  # Voltage when batteries are 0% (time to recharge!)

def convert_to_percentage(voltage):
    """Converts a voltage reading to a battery percentage."""
    # Ensure voltage is within the defined range
    if voltage > MAX_VOLTAGE:
        voltage = MAX_VOLTAGE
    if voltage < MIN_VOLTAGE:
        voltage = MIN_VOLTAGE
    
    # Calculate the percentage using a linear scale
    percentage = ((voltage - MIN_VOLTAGE) / (MAX_VOLTAGE - MIN_VOLTAGE)) * 100
    return percentage

print("Starting battery monitor...")
print("Press Ctrl+C to exit.")

try:
    while True:
        # Read the raw voltage from the PiCrawler's board
        current_voltage = power.power_read()
        
        # Calculate the battery percentage
        charge_level = convert_to_percentage(current_voltage)
        
        # Print the status
        # The ':.2f' formats the number to two decimal places.
        print(f"Voltage: {current_voltage:.2f}V | Charge Level: {charge_level:.1f}%")
        
        # Wait for 1 second before the next reading
        time.sleep(1)

except KeyboardInterrupt:
    print("\nMonitor stopped.")
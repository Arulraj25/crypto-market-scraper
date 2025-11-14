#!/usr/bin/env python3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
from datetime import datetime
import time
import matplotlib.pyplot as plt
import seaborn as sns

def setup_driver():
    """Setup Chrome driver"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def scrape_crypto_data():
    """Scrape cryptocurrency data from CoinMarketCap"""
    driver = setup_driver()
    try:
        print("🌐 Loading CoinMarketCap...")
        driver.get("https://coinmarketcap.com/")
        
        # Wait for page to load
        time.sleep(10)
        
        print("✅ Page loaded. Extracting data...")
        
        crypto_data = []
        
        # Get all table rows
        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        print(f"📊 Found {len(rows)} cryptocurrency rows")
        
        for i, row in enumerate(rows[:10]):  # Get top 10
            try:
                # Get all columns in the row
                cols = row.find_elements(By.TAG_NAME, "td")
                
                if len(cols) >= 8:
                    # Extract text from each column
                    row_data = [col.text for col in cols]
                    
                    crypto = {
                        'Rank': row_data[1] if len(row_data) > 1 else str(i+1),
                        'Name': row_data[2] if len(row_data) > 2 else f"Crypto_{i+1}",
                        'Price': row_data[3] if len(row_data) > 3 else "N/A",
                        '24h_Change': row_data[4] if len(row_data) > 4 else "N/A",
                        'Market_Cap': row_data[6] if len(row_data) > 6 else "N/A",
                        'Volume_24h': row_data[7] if len(row_data) > 7 else "N/A",
                        'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                    crypto_data.append(crypto)
                    print(f"✅ {crypto['Rank']}. {crypto['Name']} - {crypto['Price']} ({crypto['24h_Change']})")
                    
            except Exception as e:
                print(f"⚠️ Error in row {i+1}: {e}")
                continue
                
        return crypto_data
        
    except Exception as e:
        print(f"❌ Scraping error: {e}")
        return None
    finally:
        driver.quit()
        print("🔚 Browser closed")

def clean_and_format_data(df):
    """Clean and format the dataframe for display and analysis"""
    df_clean = df.copy()
    
    # Clean numeric columns
    def clean_numeric(value):
        if not isinstance(value, str):
            return None
        # Remove currency symbols, commas, and convert to float
        cleaned = value.replace('$', '').replace(',', '').replace('%', '').replace('+', '')
        try:
            return float(cleaned)
        except:
            return None
    
    # Create numeric columns for analysis
    df_clean['Price_Numeric'] = df_clean['Price'].apply(clean_numeric)
    df_clean['Market_Cap_Numeric'] = df_clean['Market_Cap'].apply(clean_numeric)
    df_clean['Volume_Numeric'] = df_clean['Volume_24h'].apply(clean_numeric)
    df_clean['Change_Numeric'] = df_clean['24h_Change'].apply(clean_numeric)
    
    return df_clean

def display_formatted_dataframe(df):
    """Display the formatted dataframe"""
    print("\n" + "="*120)
    print("📊 TOP 10 CRYPTOCURRENCIES - LIVE MARKET DATA")
    print("="*120)
    
    # Create formatted display columns
    display_data = []
    for _, row in df.iterrows():
        display_data.append({
            'Rank': row['Rank'],
            'Name': row['Name'],
            'Price': row['Price'],
            '24h Change': row['24h_Change'],
            'Market Cap': row['Market_Cap'],
            '24h Volume': row['Volume_24h']
        })
    
    display_df = pd.DataFrame(display_data)
    
    # Set display options for better formatting
    pd.set_option('display.width', 120)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.colheader_justify', 'center')
    
    print(display_df.to_string(index=False))
    print(f"\n🕒 Last Updated: {df['Timestamp'].iloc[0]}")
    
    return display_df

def create_visualizations(df):
    """Create comprehensive visualizations"""
    print("\n📈 Generating Market Analysis Visualizations...")
    
    # Set up the style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with subplots
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Cryptocurrency Market Dashboard - Top 10 Analysis', fontsize=16, fontweight='bold')
    
    # 1. Price Comparison Chart
    bars1 = ax1.bar(df['Name'], df['Price_Numeric'], color='#3498db', alpha=0.8, edgecolor='black')
    ax1.set_title('💰 Cryptocurrency Prices (USD)', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price ($)', fontweight='bold')
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, value in zip(bars1, df['Price_Numeric']):
        if value > 1000:
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f'${value:,.0f}', 
                    ha='center', va='bottom', fontsize=9, fontweight='bold')
        else:
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f'${value:.2f}', 
                    ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 2. 24h Price Change Chart
    colors = ['#27ae60' if x > 0 else '#e74c3c' for x in df['Change_Numeric']]
    bars2 = ax2.bar(df['Name'], df['Change_Numeric'], color=colors, alpha=0.8, edgecolor='black')
    ax2.set_title('📈 24h Price Change (%)', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Price Change (%)', fontweight='bold')
    ax2.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    ax2.tick_params(axis='x', rotation=45)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, value in zip(bars2, df['Change_Numeric']):
        ax2.text(bar.get_x() + bar.get_width()/2, value, f'{value:+.2f}%', 
                ha='center', va='bottom' if value > 0 else 'top', fontsize=9, fontweight='bold')
    
    # 3. Market Capitalization Chart
    market_cap_billions = df['Market_Cap_Numeric'] / 1e9
    bars3 = ax3.bar(df['Name'], market_cap_billions, color='#2ecc71', alpha=0.8, edgecolor='black')
    ax3.set_title('🏦 Market Capitalization (Billions USD)', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Market Cap ($B)', fontweight='bold')
    ax3.tick_params(axis='x', rotation=45)
    ax3.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, value in zip(bars3, market_cap_billions):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f'${value:,.0f}B', 
                ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 4. Market Dominance Pie Chart
    total_mcap = df['Market_Cap_Numeric'].sum()
    sizes = (df['Market_Cap_Numeric'] / total_mcap) * 100
    
    # Create pie chart with better styling
    wedges, texts, autotexts = ax4.pie(
        sizes, 
        labels=df['Name'], 
        autopct='%1.1f%%',
        startangle=90,
        colors=plt.cm.Set3.colors,
        textprops={'fontsize': 10}
    )
    ax4.set_title('🥧 Market Dominance Distribution', fontsize=14, fontweight='bold')
    
    # Improve pie chart text
    for autotext in autotexts:
        autotext.set_color('black')
        autotext.set_fontweight('bold')
    
    plt.tight_layout()
    
    # Save the dashboard
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plt.savefig(f'crypto_dashboard_{timestamp}.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.show()
    
    print(f"✅ Dashboard saved as 'crypto_dashboard_{timestamp}.png'")

def main():
    print("="*70)
    print("🚀 CRYPTOCURRENCY MARKET DATA SCRAPER & ANALYZER")
    print("="*70)
    
    # Scrape data
    crypto_data = scrape_crypto_data()
    
    if not crypto_data:
        print("\n❌ No data could be scraped. Using sample data for demonstration.")
        # Fallback to sample data
        crypto_data = [
            {'Rank': '1', 'Name': 'Bitcoin', 'Price': '$97,569.83', '24h_Change': '+0.97%', 'Market_Cap': '$1.95T', 'Volume_24h': '$113.10B', 'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            {'Rank': '2', 'Name': 'Ethereum', 'Price': '$3,237.61', '24h_Change': '+1.77%', 'Market_Cap': '$390.77B', 'Volume_24h': '$52.79B', 'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            {'Rank': '3', 'Name': 'Tether', 'Price': '$1.00', '24h_Change': '+0.02%', 'Market_Cap': '$184.02B', 'Volume_24h': '$181.80B', 'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            {'Rank': '4', 'Name': 'XRP', 'Price': '$2.32', '24h_Change': '+1.72%', 'Market_Cap': '$139.45B', 'Volume_24h': '$7.71B', 'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            {'Rank': '5', 'Name': 'BNB', 'Price': '$925.67', '24h_Change': '+1.57%', 'Market_Cap': '$127.50B', 'Volume_24h': '$3.42B', 'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
        ]
    
    # Create DataFrame
    df = pd.DataFrame(crypto_data)
    
    # Clean data for analysis
    df_clean = clean_and_format_data(df)
    
    # Display formatted DataFrame (NO RAW DATA)
    display_formatted_dataframe(df_clean)
    
    # Save to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"crypto_market_data_{timestamp}.csv"
    df.to_csv(csv_filename, index=False)
    print(f"\n💾 Data exported to: {csv_filename}")
    
    # Show summary statistics
    print(f"\n📈 MARKET SUMMARY:")
    print(f"   • Total Cryptocurrencies: {len(df)}")
    print(f"   • Data Source: {'Live Web Scraping' if 'Bitcoin' in df['Name'].values else 'Sample Data'}")
    print(f"   • Analysis Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Automatically create visualizations
    print("\n🎨 Generating comprehensive market visualizations...")
    try:
        create_visualizations(df_clean)
        print("✅ Analysis completed successfully!")
    except Exception as e:
        print(f"⚠️ Visualization error: {e}")
        print("   Make sure matplotlib and seaborn are installed:")
        print("   pip install matplotlib seaborn")

if __name__ == "__main__":
    main()
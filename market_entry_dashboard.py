"""
Market Entry Strategy Dashboard (Consulting Simulation)

A comprehensive tool for generating market entry analysis reports including:
- Excel model with financial projections and scenarios
- PowerPoint presentation with consulting-style recommendations
- Data-driven insights from yfinance and local CSV files

Author: AI Assistant
Date: 2025-08-27
"""

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
import os
import sys
from pathlib import Path

# Excel and PowerPoint libraries
try:
    import openpyxl
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, BarChart, Reference
    from openpyxl.styles import Font, PatternFill, Alignment
except ImportError:
    print("Installing openpyxl...")
    os.system("pip install openpyxl")
    import openpyxl
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, BarChart, Reference
    from openpyxl.styles import Font, PatternFill, Alignment

try:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
except ImportError:
    print("Installing python-pptx...")
    os.system("pip install python-pptx")
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor

warnings.filterwarnings('ignore')

# Set matplotlib style for professional charts
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

class MarketEntryDashboard:
    """Main class for Market Entry Strategy Dashboard"""
    
    def __init__(self, config=None):
        """Initialize with configuration parameters"""
        # Start with default config
        self.config = self._default_config()
        
        # Update with custom config if provided
        if config:
            self.config.update(config)
            
        self.data = {}
        self.model_results = {}
        self.charts_data = {}
        
        # Create output directories
        self._setup_directories()
        
    def _default_config(self):
        """Default configuration settings"""
        return {
            'target_company': 'TechCorp Inc.',
            'industry': 'E-commerce Technology',
            'target_country': 'Vietnam',
            'competitor_tickers': ['SHOP', 'AMZN', 'BABA', 'SE'],
            'market_index_ticker': '^VNINDEX',  # Vietnam Index
            'forecast_horizon': 5,
            'discount_rate': 0.12,
            'base_year': 2024,
            'scenarios': {
                'Conservative': {'tam_capture': 0.5, 'growth_adj': 0.8, 'som_ramp': [0.1, 0.15, 0.2, 0.22, 0.25]},
                'Base': {'tam_capture': 1.0, 'growth_adj': 1.0, 'som_ramp': [0.2, 0.35, 0.5, 0.6, 0.7]},
                'Aggressive': {'tam_capture': 1.5, 'growth_adj': 1.2, 'som_ramp': [0.3, 0.5, 0.7, 0.85, 1.0]}
            }
        }
    
    def _setup_directories(self):
        """Create necessary directories"""
        for directory in ['data', 'outputs', 'figures']:
            Path(directory).mkdir(exist_ok=True)
    
    def data_ingestion(self):
        """Load CSV files and yfinance data"""
        print("📊 Loading data sources...")
        
        # Required CSV files
        csv_files = {
            'macro_gdp': 'data/macro_gdp.csv',
            'market_size': 'data/market_size.csv', 
            'customers': 'data/customers.csv',
            'risks': 'data/risks.csv'
        }
        
        # Load CSV files
        for key, filepath in csv_files.items():
            if not Path(filepath).exists():
                raise FileNotFoundError(f"❌ Required file missing: {filepath}")
            
            try:
                self.data[key] = pd.read_csv(filepath)
                print(f"✅ Loaded {filepath}")
            except Exception as e:
                raise Exception(f"❌ Error loading {filepath}: {str(e)}")
        
        # Load yfinance data
        try:
            # Market index data
            print(f"📈 Fetching market index data: {self.config['market_index_ticker']}")
            index_data = yf.download(self.config['market_index_ticker'], 
                                   start='2020-01-01', 
                                   end=datetime.now().strftime('%Y-%m-%d'))
            if not index_data.empty:
                self.data['market_index'] = index_data
                print(f"✅ Loaded market index data")
            else:
                print(f"⚠️ No data found for {self.config['market_index_ticker']}, using synthetic data")
                self._create_synthetic_index_data()
            
            # Competitor data
            print(f"📈 Fetching competitor data: {self.config['competitor_tickers']}")
            competitor_data = {}
            for ticker in self.config['competitor_tickers']:
                try:
                    stock_data = yf.download(ticker, 
                                           start='2020-01-01', 
                                           end=datetime.now().strftime('%Y-%m-%d'))
                    if not stock_data.empty:
                        competitor_data[ticker] = stock_data
                        print(f"✅ Loaded {ticker}")
                    else:
                        print(f"⚠️ No data for {ticker}")
                except Exception as e:
                    print(f"⚠️ Error loading {ticker}: {str(e)}")
            
            self.data['competitors'] = competitor_data
            
        except Exception as e:
            print(f"⚠️ yfinance connection issue: {str(e)}")
            print("Using synthetic market data for demonstration")
            self._create_synthetic_market_data()
    
    def _create_synthetic_index_data(self):
        """Create synthetic market index data if yfinance fails"""
        dates = pd.date_range('2020-01-01', datetime.now(), freq='D')
        np.random.seed(42)
        prices = 1000 * np.cumprod(1 + np.random.normal(0.0005, 0.02, len(dates)))
        
        self.data['market_index'] = pd.DataFrame({
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, len(dates))
        }, index=dates)
    
    def _create_synthetic_market_data(self):
        """Create synthetic competitor data if yfinance fails"""
        self._create_synthetic_index_data()
        
        # Create synthetic competitor data
        competitor_data = {}
        for ticker in self.config['competitor_tickers']:
            dates = pd.date_range('2020-01-01', datetime.now(), freq='D')
            np.random.seed(hash(ticker) % 1000)
            base_price = np.random.uniform(50, 500)
            prices = base_price * np.cumprod(1 + np.random.normal(0.0008, 0.025, len(dates)))
            
            competitor_data[ticker] = pd.DataFrame({
                'Close': prices,
                'Volume': np.random.randint(500000, 5000000, len(dates))
            }, index=dates)
        
        self.data['competitors'] = competitor_data
    
    def competitor_analysis(self):
        """Analyze competitor performance using yfinance data"""
        print("🏢 Analyzing competitor landscape...")
        
        if 'competitors' not in self.data or not self.data['competitors']:
            print("⚠️ No competitor data available")
            return
        
        competitor_metrics = {}
        
        for ticker, data in self.data['competitors'].items():
            if data.empty:
                continue
                
            try:
                # Calculate key metrics with error handling
                latest_price = float(data['Close'].iloc[-1])
                
                # Handle year-ago price calculation
                if len(data) > 252:
                    year_ago_price = float(data['Close'].iloc[-252])
                else:
                    year_ago_price = float(data['Close'].iloc[0])
                
                # Calculate YTD return
                if year_ago_price > 0:
                    ytd_return = (latest_price - year_ago_price) / year_ago_price * 100
                else:
                    ytd_return = 0.0
                
                # Volatility (30-day) with proper handling
                price_changes = data['Close'].pct_change().dropna()
                if len(price_changes) >= 30:
                    volatility_30d = price_changes.rolling(30).std().dropna()
                    if not volatility_30d.empty and not pd.isna(volatility_30d.iloc[-1]):
                        volatility = float(volatility_30d.iloc[-1]) * np.sqrt(252) * 100
                    else:
                        volatility = 0.0
                else:
                    volatility = 0.0
                
                # Trading volume trend
                avg_volume = float(data['Volume'].rolling(30).mean().iloc[-1])
                if pd.isna(avg_volume):
                    avg_volume = float(data['Volume'].mean())
                
                competitor_metrics[ticker] = {
                    'current_price': latest_price,
                    'ytd_return': ytd_return,
                    'volatility': volatility,
                    'avg_volume': avg_volume,
                    'market_cap_proxy': latest_price * avg_volume / 1000  # Simplified proxy
                }
                
            except Exception as e:
                print(f"⚠️ Error processing {ticker}: {str(e)}")
                # Provide default values for problematic tickers
                competitor_metrics[ticker] = {
                    'current_price': 0.0,
                    'ytd_return': 0.0,
                    'volatility': 0.0,
                    'avg_volume': 0.0,
                    'market_cap_proxy': 0.0
                }
        
        if competitor_metrics:
            self.data['competitor_metrics'] = pd.DataFrame(competitor_metrics).T
            print("✅ Competitor analysis complete")
        else:
            print("⚠️ No valid competitor metrics generated")
    
    def financial_model(self):
        """Build financial projections with scenario analysis"""
        print("💰 Building financial model...")
        
        # Extract base data
        country_data = self.data['macro_gdp'][
            self.data['macro_gdp']['country'] == self.config['target_country']
        ].sort_values('year')
        
        market_data = self.data['market_size'][
            self.data['market_size']['country'] == self.config['target_country']
        ].sort_values('year')
        
        customer_data = self.data['customers'][
            self.data['customers']['country'] == self.config['target_country']
        ]
        
        # Calculate TAM (Total Addressable Market)
        latest_market = market_data.iloc[-1]['market_usd_m']
        gdp_growth = country_data['gdp_growth_pct'].mean() / 100
        
        # Project market size
        years = list(range(self.config['base_year'], 
                          self.config['base_year'] + self.config['forecast_horizon']))
        
        scenarios = {}
        for scenario_name, params in self.config['scenarios'].items():
            # Market projections
            tam_projection = []
            sam_projection = []
            som_projection = []
            
            for i, year in enumerate(years):
                # TAM grows with GDP + market expansion
                tam = latest_market * (1 + gdp_growth * params['growth_adj']) ** (year - self.config['base_year'])
                tam *= params['tam_capture']
                
                # SAM is our serviceable portion (assume 60% of TAM)
                sam = tam * 0.6
                
                # SOM is our market share ramp
                som_share = params['som_ramp'][i] if i < len(params['som_ramp']) else params['som_ramp'][-1]
                som = sam * som_share / 100
                
                tam_projection.append(tam)
                sam_projection.append(sam)
                som_projection.append(som)
            
            # Revenue and cost model
            revenue = som_projection
            
            # Cost structure (as % of revenue)
            cogs = [r * 0.35 for r in revenue]  # 35% COGS
            sales_marketing = [r * 0.25 for r in revenue]  # 25% S&M
            rd = [r * 0.15 for r in revenue]  # 15% R&D
            admin = [r * 0.10 for r in revenue]  # 10% Admin
            
            # EBITDA calculation
            total_costs = [c + s + r + a for c, s, r, a in zip(cogs, sales_marketing, rd, admin)]
            ebitda = [rev - cost for rev, cost in zip(revenue, total_costs)]
            
            # Cash flow projections
            tax_rate = 0.25
            capex = [r * 0.05 for r in revenue]  # 5% CapEx
            
            # Free cash flow
            free_cash_flow = []
            for i in range(len(years)):
                ebit = ebitda[i] * 0.9  # Assume some depreciation
                tax = max(0, ebit * tax_rate)
                fcf = ebit - tax - capex[i]
                free_cash_flow.append(fcf)
            
            # NPV calculation
            discount_factors = [(1 + self.config['discount_rate']) ** -i for i in range(1, len(years) + 1)]
            npv = sum(fcf * df for fcf, df in zip(free_cash_flow, discount_factors))
            
            scenarios[scenario_name] = {
                'years': years,
                'tam': tam_projection,
                'sam': sam_projection,
                'som': som_projection,
                'revenue': revenue,
                'ebitda': ebitda,
                'free_cash_flow': free_cash_flow,
                'npv': npv
            }
        
        self.model_results = scenarios
        print("✅ Financial model complete")
    
    def generate_charts(self):
        """Generate PNG charts for presentations"""
        print("📊 Generating charts...")
        
        # Chart 1: Market Size Projection
        plt.figure(figsize=(12, 8))
        for scenario, data in self.model_results.items():
            plt.plot(data['years'], data['tam'], marker='o', linewidth=2, label=f'{scenario} - TAM')
            plt.plot(data['years'], data['som'], marker='s', linewidth=2, linestyle='--', label=f'{scenario} - SOM')
        
        plt.title('Market Size Projections by Scenario', fontsize=16, fontweight='bold')
        plt.xlabel('Year', fontsize=12)
        plt.ylabel('Market Size (USD Million)', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('figures/market_projections.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Chart 2: Revenue & EBITDA Projections
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        scenarios_data = list(self.model_results.items())
        base_scenario = scenarios_data[1][1]  # Assuming 'Base' is second
        
        ax1.bar(base_scenario['years'], base_scenario['revenue'], alpha=0.7, label='Revenue')
        ax1.bar(base_scenario['years'], base_scenario['ebitda'], alpha=0.7, label='EBITDA')
        ax1.set_title('Base Case: Revenue & EBITDA', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Year')
        ax1.set_ylabel('USD Million')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # NPV comparison
        scenario_names = list(self.model_results.keys())
        npv_values = [self.model_results[s]['npv'] for s in scenario_names]
        colors = ['red', 'blue', 'green']
        
        ax2.bar(scenario_names, npv_values, color=colors, alpha=0.7)
        ax2.set_title('NPV by Scenario', fontsize=14, fontweight='bold')
        ax2.set_ylabel('NPV (USD Million)')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('figures/financial_projections.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Chart 3: Competitor Performance
        if 'competitor_metrics' in self.data and not self.data['competitor_metrics'].empty:
            plt.figure(figsize=(12, 6))
            comp_data = self.data['competitor_metrics']
            
            # Clean data and handle NaN values
            comp_data_clean = comp_data.fillna(0)  # Replace NaN with 0
            
            plt.subplot(1, 2, 1)
            # Convert to float and handle any remaining issues
            ytd_returns = [float(x) if not pd.isna(x) else 0 for x in comp_data_clean['ytd_return']]
            plt.bar(comp_data_clean.index, ytd_returns, alpha=0.7)
            plt.title('Competitor YTD Returns (%)', fontsize=12, fontweight='bold')
            plt.ylabel('Return (%)')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            
            plt.subplot(1, 2, 2)
            volatilities = [float(x) if not pd.isna(x) else 0 for x in comp_data_clean['volatility']]
            plt.bar(comp_data_clean.index, volatilities, alpha=0.7, color='orange')
            plt.title('Competitor Volatility (%)', fontsize=12, fontweight='bold')
            plt.ylabel('Volatility (%)')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('figures/competitor_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # Chart 4: Risk Assessment
        risk_data = self.data['risks'][self.data['risks']['country'] == self.config['target_country']]
        
        plt.figure(figsize=(10, 6))
        plt.barh(risk_data['factor'], risk_data['score_1_to_5'], alpha=0.7, color='coral')
        plt.title(f'Risk Assessment - {self.config["target_country"]}', fontsize=14, fontweight='bold')
        plt.xlabel('Risk Score (1=Low, 5=High)')
        plt.xlim(0, 5)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('figures/risk_assessment.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ Charts generated and saved to figures/")
    
    def build_excel(self):
        """Create comprehensive Excel model"""
        print("📋 Building Excel model...")
        
        wb = Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Sheet 1: Executive Summary
        ws_summary = wb.create_sheet("Executive Summary")
        self._build_summary_sheet(ws_summary)
        
        # Sheet 2: Macro Indicators
        ws_macro = wb.create_sheet("Macro Indicators")
        self._build_macro_sheet(ws_macro)
        
        # Sheet 3: Market Size
        ws_market = wb.create_sheet("Market Size")
        self._build_market_sheet(ws_market)
        
        # Sheet 4: Competitors
        ws_competitors = wb.create_sheet("Competitors")
        self._build_competitors_sheet(ws_competitors)
        
        # Sheet 5: Customer Segments
        ws_customers = wb.create_sheet("Customer Segments")
        self._build_customers_sheet(ws_customers)
        
        # Sheet 6: Financial Model
        ws_financial = wb.create_sheet("Financial Model")
        self._build_financial_sheet(ws_financial)
        
        # Sheet 7: Scenarios
        ws_scenarios = wb.create_sheet("Scenarios")
        self._build_scenarios_sheet(ws_scenarios)
        
        # Save workbook
        wb.save("outputs/market_entry_model.xlsx")
        print("✅ Excel model saved to outputs/market_entry_model.xlsx")
    
    def _build_summary_sheet(self, ws):
        """Build executive summary sheet"""
        # Header
        ws['A1'] = f"Market Entry Strategy - {self.config['target_company']}"
        ws['A1'].font = Font(size=16, bold=True)
        
        ws['A3'] = f"Target Market: {self.config['target_country']}"
        ws['A4'] = f"Industry: {self.config['industry']}"
        ws['A5'] = f"Analysis Date: {datetime.now().strftime('%Y-%m-%d')}"
        
        # Key metrics
        base_scenario = self.model_results.get('Base', {})
        if base_scenario:
            ws['A7'] = "Key Financial Metrics (Base Case)"
            ws['A7'].font = Font(bold=True)
            
            ws['A8'] = "5-Year Revenue (USD M):"
            ws['B8'] = sum(base_scenario.get('revenue', [0]))
            
            ws['A9'] = "NPV (USD M):"
            ws['B9'] = base_scenario.get('npv', 0)
            
            ws['A10'] = "Peak Market Share (%):"
            peak_som = max(base_scenario.get('som', [0]))
            peak_sam = max(base_scenario.get('sam', [1]))
            ws['B10'] = (peak_som / peak_sam * 100) if peak_sam > 0 else 0
    
    def _build_macro_sheet(self, ws):
        """Build macro indicators sheet"""
        # Title
        ws['A1'] = "Macroeconomic Indicators"
        ws['A1'].font = Font(size=14, bold=True)
        
        # GDP data
        country_data = self.data['macro_gdp'][
            self.data['macro_gdp']['country'] == self.config['target_country']
        ]
        
        # Headers
        headers = ['Year', 'GDP (USD B)', 'GDP Growth (%)']
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=i, value=header)
            cell.font = Font(bold=True)
        
        # Data
        for idx, (_, row) in enumerate(country_data.iterrows()):
            ws.cell(row=4+idx, column=1, value=row['year'])
            ws.cell(row=4+idx, column=2, value=row['gdp_usd_b'])
            ws.cell(row=4+idx, column=3, value=row['gdp_growth_pct'])
    
    def _build_market_sheet(self, ws):
        """Build market size sheet"""
        ws['A1'] = "Market Size Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Current market data
        market_data = self.data['market_size'][
            self.data['market_size']['country'] == self.config['target_country']
        ]
        
        headers = ['Year', 'Category', 'Market Size (USD M)']
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=i, value=header)
            cell.font = Font(bold=True)
        
        for idx, (_, row) in enumerate(market_data.iterrows()):
            ws.cell(row=4+idx, column=1, value=row['year'])
            ws.cell(row=4+idx, column=2, value=row['category'])
            ws.cell(row=4+idx, column=3, value=row['market_usd_m'])
        
        # Projections
        ws['A12'] = "Market Projections"
        ws['A12'].font = Font(bold=True)
        
        if 'Base' in self.model_results:
            base_data = self.model_results['Base']
            proj_headers = ['Year', 'TAM (USD M)', 'SAM (USD M)', 'SOM (USD M)']
            
            for i, header in enumerate(proj_headers, 1):
                cell = ws.cell(row=14, column=i, value=header)
                cell.font = Font(bold=True)
            
            for i, year in enumerate(base_data['years']):
                ws.cell(row=15+i, column=1, value=year)
                ws.cell(row=15+i, column=2, value=base_data['tam'][i])
                ws.cell(row=15+i, column=3, value=base_data['sam'][i])
                ws.cell(row=15+i, column=4, value=base_data['som'][i])
    
    def _build_competitors_sheet(self, ws):
        """Build competitors analysis sheet"""
        ws['A1'] = "Competitor Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        if 'competitor_metrics' in self.data and not self.data['competitor_metrics'].empty:
            comp_data = self.data['competitor_metrics']
            
            headers = ['Ticker', 'Current Price', 'YTD Return (%)', 'Volatility (%)', 'Avg Volume']
            for i, header in enumerate(headers, 1):
                cell = ws.cell(row=3, column=i, value=header)
                cell.font = Font(bold=True)
            
            for idx, (ticker, row) in enumerate(comp_data.iterrows()):
                ws.cell(row=4+idx, column=1, value=ticker)
                ws.cell(row=4+idx, column=2, value=row['current_price'])
                ws.cell(row=4+idx, column=3, value=row['ytd_return'])
                ws.cell(row=4+idx, column=4, value=row['volatility'])
                ws.cell(row=4+idx, column=5, value=row['avg_volume'])
    
    def _build_customers_sheet(self, ws):
        """Build customer segments sheet"""
        ws['A1'] = "Customer Segments"
        ws['A1'].font = Font(size=14, bold=True)
        
        customer_data = self.data['customers'][
            self.data['customers']['country'] == self.config['target_country']
        ]
        
        headers = ['Segment', 'Population (M)', 'Penetration (%)', 'Avg Spend (USD)']
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=i, value=header)
            cell.font = Font(bold=True)
        
        for idx, (_, row) in enumerate(customer_data.iterrows()):
            ws.cell(row=4+idx, column=1, value=row['segment'])
            ws.cell(row=4+idx, column=2, value=row['population_m'])
            ws.cell(row=4+idx, column=3, value=row['penetration_pct'])
            ws.cell(row=4+idx, column=4, value=row['avg_spend_usd'])
    
    def _build_financial_sheet(self, ws):
        """Build financial model sheet"""
        ws['A1'] = "Financial Model (Base Case)"
        ws['A1'].font = Font(size=14, bold=True)
        
        if 'Base' in self.model_results:
            base_data = self.model_results['Base']
            
            headers = ['Year', 'Revenue', 'EBITDA', 'Free Cash Flow']
            for i, header in enumerate(headers, 1):
                cell = ws.cell(row=3, column=i, value=header)
                cell.font = Font(bold=True)
            
            for i, year in enumerate(base_data['years']):
                ws.cell(row=4+i, column=1, value=year)
                ws.cell(row=4+i, column=2, value=base_data['revenue'][i])
                ws.cell(row=4+i, column=3, value=base_data['ebitda'][i])
                ws.cell(row=4+i, column=4, value=base_data['free_cash_flow'][i])
    
    def _build_scenarios_sheet(self, ws):
        """Build scenarios comparison sheet"""
        ws['A1'] = "Scenario Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        
        # NPV comparison
        ws['A3'] = "NPV Comparison (USD M)"
        ws['A3'].font = Font(bold=True)
        
        ws['A4'] = "Scenario"
        ws['B4'] = "NPV"
        
        for i, (scenario, data) in enumerate(self.model_results.items()):
            ws.cell(row=5+i, column=1, value=scenario)
            ws.cell(row=5+i, column=2, value=data['npv'])
    
    def build_ppt(self):
        """Create PowerPoint presentation"""
        print("📁 Building PowerPoint presentation...")
        
        prs = Presentation()
        
        # Slide 1: Title
        self._add_title_slide(prs)
        
        # Slide 2: Executive Summary
        self._add_exec_summary_slide(prs)
        
        # Slide 3: Market Overview
        self._add_market_overview_slide(prs)
        
        # Slide 4: Competitor Landscape
        self._add_competitor_slide(prs)
        
        # Slide 5: Financial Projections
        self._add_financial_slide(prs)
        
        # Slide 6: Risk Assessment
        self._add_risk_slide(prs)
        
        # Slide 7: Recommendation
        self._add_recommendation_slide(prs)
        
        # Save presentation
        prs.save("outputs/market_entry_recommendation.pptx")
        print("✅ PowerPoint presentation saved to outputs/market_entry_recommendation.pptx")
    
    def _add_title_slide(self, prs):
        """Add title slide"""
        slide_layout = prs.slide_layouts[0]  # Title slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = f"Market Entry Strategy"
        subtitle.text = f"{self.config['target_company']}\n{self.config['target_country']} Market Analysis\n{datetime.now().strftime('%B %Y')}"
    
    def _add_exec_summary_slide(self, prs):
        """Add executive summary slide"""
        slide_layout = prs.slide_layouts[1]  # Title and Content
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Executive Summary"
        
        base_scenario = self.model_results.get('Base', {})
        if base_scenario:
            npv = base_scenario.get('npv', 0)
            total_revenue = sum(base_scenario.get('revenue', [0]))
            
            recommendation = "GO" if npv > 0 else "NO-GO"
            
            content.text = f"""Key Findings:
• Market Opportunity: {self.config['target_country']} {self.config['industry']}
• 5-Year Revenue Potential: ${total_revenue:.1f}M
• Net Present Value: ${npv:.1f}M
• Strategic Recommendation: {recommendation}

{"Rationale: Positive NPV indicates attractive market opportunity with favorable risk-return profile." if npv > 0 else "Rationale: Negative NPV suggests market entry may not generate adequate returns given current assumptions."}"""
    
    def _add_market_overview_slide(self, prs):
        """Add market overview slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = f"{self.config['target_country']} Market Overview"
        
        # Get latest GDP data
        country_data = self.data['macro_gdp'][
            self.data['macro_gdp']['country'] == self.config['target_country']
        ].sort_values('year')
        
        market_data = self.data['market_size'][
            self.data['market_size']['country'] == self.config['target_country']
        ].sort_values('year')
        
        latest_gdp = country_data.iloc[-1]
        latest_market = market_data.iloc[-1]
        avg_growth = country_data['gdp_growth_pct'].mean()
        
        content.text = f"""Economic Fundamentals:
• GDP ({latest_gdp['year']}): ${latest_gdp['gdp_usd_b']:.1f}B
• Average GDP Growth: {avg_growth:.1f}%
• Market Size ({latest_market['year']}): ${latest_market['market_usd_m']:.0f}M
• Industry: {latest_market['category']}

Key Drivers:
• Growing digital adoption
• Rising middle class
• Favorable demographics
• Government support for digitalization"""
    
    def _add_competitor_slide(self, prs):
        """Add competitor landscape slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Competitive Landscape"
        
        if 'competitor_metrics' in self.data and not self.data['competitor_metrics'].empty:
            comp_data = self.data['competitor_metrics']
            
            # Find best and worst performers
            best_performer = comp_data['ytd_return'].idxmax()
            worst_performer = comp_data['ytd_return'].idxmin()
            
            content.text = f"""Key Competitors Analysis:
• Tracked Tickers: {', '.join(self.config['competitor_tickers'])}
• Best Performer: {best_performer} ({comp_data.loc[best_performer, 'ytd_return']:.1f}% YTD)
• Worst Performer: {worst_performer} ({comp_data.loc[worst_performer, 'ytd_return']:.1f}% YTD)
• Average Volatility: {comp_data['volatility'].mean():.1f}%

Competitive Advantages:
• Local market knowledge
• Agile technology platform
• Strategic partnerships
• Customer-centric approach"""
        else:
            content.text = """Competitive Landscape:
• Market fragmented with multiple players
• Opportunity for differentiation
• Focus on local partnerships
• Technology-driven competitive advantage"""
    
    def _add_financial_slide(self, prs):
        """Add financial projections slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Financial Projections"
        
        if 'Base' in self.model_results:
            base_data = self.model_results['Base']
            
            # Key metrics
            year_1_revenue = base_data['revenue'][0]
            year_5_revenue = base_data['revenue'][-1]
            total_revenue = sum(base_data['revenue'])
            peak_ebitda = max(base_data['ebitda'])
            
            content.text = f"""Base Case Scenario:
• Year 1 Revenue: ${year_1_revenue:.1f}M
• Year 5 Revenue: ${year_5_revenue:.1f}M
• 5-Year Total Revenue: ${total_revenue:.1f}M
• Peak EBITDA: ${peak_ebitda:.1f}M
• NPV @ {self.config['discount_rate']:.0%}: ${base_data['npv']:.1f}M

Scenario Comparison:"""
            
            for scenario, data in self.model_results.items():
                content.text += f"\n• {scenario}: NPV ${data['npv']:.1f}M"
    
    def _add_risk_slide(self, prs):
        """Add risk assessment slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Risk Assessment"
        
        risk_data = self.data['risks'][
            self.data['risks']['country'] == self.config['target_country']
        ]
        
        # Calculate average risk score
        avg_risk = risk_data['score_1_to_5'].mean()
        risk_level = "Low" if avg_risk < 2.5 else "Medium" if avg_risk < 3.5 else "High"
        
        # Find highest risk factor
        highest_risk = risk_data.loc[risk_data['score_1_to_5'].idxmax()]
        
        content.text = f"""Risk Profile Summary:
• Overall Risk Level: {risk_level} ({avg_risk:.1f}/5.0)
• Highest Risk: {highest_risk['factor']} ({highest_risk['score_1_to_5']:.1f}/5.0)

Key Risk Factors:"""
        
        for _, risk in risk_data.iterrows():
            content.text += f"\n• {risk['factor']}: {risk['score_1_to_5']:.1f}/5.0"
        
        content.text += "\n\nMitigation Strategies:\n• Local partnerships\n• Phased market entry\n• Currency hedging\n• Regulatory compliance"
    
    def _add_recommendation_slide(self, prs):
        """Add final recommendation slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Strategic Recommendation"
        
        base_npv = self.model_results.get('Base', {}).get('npv', 0)
        recommendation = "PROCEED WITH MARKET ENTRY" if base_npv > 0 else "DEFER MARKET ENTRY"
        
        if base_npv > 0:
            content.text = f"""Recommendation: {recommendation}

Key Success Factors:
• Positive NPV of ${base_npv:.1f}M indicates strong value creation potential
• Growing market with favorable demographics
• Manageable competitive landscape
• Acceptable risk profile

Next Steps:
• Finalize local partnerships
• Develop market entry timeline
• Secure regulatory approvals
• Launch pilot program in key cities
• Monitor KPIs and adjust strategy"""
        else:
            content.text = f"""Recommendation: {recommendation}

Key Concerns:
• Negative NPV of ${base_npv:.1f}M suggests insufficient returns
• High competitive intensity
• Market access challenges
• Regulatory uncertainties

Alternative Strategies:
• Reassess market positioning
• Consider strategic partnerships
• Evaluate adjacent markets
• Monitor market evolution"""
    
    def run_analysis(self):
        """Execute complete market entry analysis"""
        print("\n🚀 Starting Market Entry Strategy Dashboard...")
        print(f"Target: {self.config['target_company']} entering {self.config['target_country']} {self.config['industry']} market\n")
        
        try:
            # Step 1: Data ingestion
            self.data_ingestion()
            
            # Step 2: Competitor analysis
            self.competitor_analysis()
            
            # Step 3: Financial modeling
            self.financial_model()
            
            # Step 4: Generate charts
            self.generate_charts()
            
            # Step 5: Build Excel model
            self.build_excel()
            
            # Step 6: Build PowerPoint presentation
            self.build_ppt()
            
            print("\n✅ Analysis Complete! Outputs saved to:")
            print("• Excel Model: outputs/market_entry_model.xlsx")
            print("• PowerPoint Deck: outputs/market_entry_recommendation.pptx")
            print("• Charts: figures/ directory")
            
            # Summary
            base_npv = self.model_results.get('Base', {}).get('npv', 0)
            recommendation = "GO" if base_npv > 0 else "NO-GO"
            print(f"\n🎯 Strategic Recommendation: {recommendation}")
            print(f"Base Case NPV: ${base_npv:.1f}M")
            
        except Exception as e:
            print(f"\n❌ Error during analysis: {str(e)}")
            raise


def main():
    """Main execution function"""
    # You can customize the configuration here
    custom_config = {
        'target_company': 'TechCorp Inc.',
        'industry': 'E-commerce Technology',
        'target_country': 'Vietnam',
        'competitor_tickers': ['SHOP', 'AMZN', 'BABA', 'SE'],
        'market_index_ticker': '^VNINDEX'
    }
    
    # Initialize and run dashboard
    dashboard = MarketEntryDashboard(custom_config)
    dashboard.run_analysis()


if __name__ == "__main__":
    main()
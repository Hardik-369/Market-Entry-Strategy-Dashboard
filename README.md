# Market Entry Strategy Dashboard (Consulting Simulation)

A comprehensive Python tool for generating market entry analysis reports including Excel models, PowerPoint presentations, and data-driven insights.

## 📋 Overview

This project creates a complete consulting-style market entry analysis that includes:
- **Excel Model**: Financial projections, scenarios, and market analysis
- **PowerPoint Deck**: Professional presentation with recommendations
- **Data-Driven Insights**: Real market data from yfinance + local CSV inputs
- **Professional Charts**: PNG exports for presentations
- **Interactive Web UI**: Streamlit-based interface for easy configuration and analysis

## 🚀 Quick Start

### Option 1: Web Interface (Recommended)

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Launch Streamlit App**
```bash
streamlit run streamlit_app.py
```

3. **Configure & Run Analysis**
- Use the sidebar to configure your analysis parameters
- Upload custom CSV files (optional)
- Click "Run Market Entry Analysis"
- View interactive results and download outputs

### Option 2: Command Line

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Run Analysis**
```bash
python market_entry_dashboard.py
```

3. **View Outputs**
- Excel Model: `outputs/market_entry_model.xlsx`
- PowerPoint Deck: `outputs/market_entry_recommendation.pptx`
- Charts: `figures/` directory

## 🌐 Web Interface Features

The Streamlit web interface provides:

### 🎯 Interactive Configuration
- **Company Settings**: Target company name and industry selection
- **Market Selection**: Choose from 6 Asian markets (Vietnam, Thailand, Indonesia, etc.)
- **Financial Parameters**: Customize forecast horizon, discount rates, base year
- **Competitor Analysis**: Select relevant competitor tickers
- **Scenario Modeling**: Choose from preset scenarios or create custom parameters

### 📊 Real-time Analytics
- **Interactive Charts**: Plotly-powered visualizations with hover details
- **Live Metrics**: Key performance indicators updated in real-time
- **Progress Tracking**: Visual progress bar during analysis
- **Error Handling**: Graceful fallbacks and clear error messages

### 📁 Data Management
- **File Upload**: Upload custom CSV files for your specific market data
- **Data Validation**: Automatic validation of uploaded data formats
- **Sample Data**: Pre-loaded sample data for immediate testing
- **Download Center**: One-click downloads for all generated outputs

### 📈 Results Dashboard
- **Multi-tab Interface**: Organized views for Charts, Financials, Competitors, Risks
- **Export Options**: Download Excel, PowerPoint, and chart files
- **Interactive Tables**: Sortable and searchable data tables
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## 📊 Data Requirements

### Required CSV Files (in `data/` directory):

#### `macro_gdp.csv`
- Columns: country, year, gdp_usd_b, gdp_growth_pct
- Economic indicators for target countries

#### `market_size.csv`
- Columns: country, year, category, market_usd_m
- Market size data by category/industry

#### `customers.csv`
- Columns: country, segment, population_m, penetration_pct, avg_spend_usd
- Customer segment analysis

#### `risks.csv`
- Columns: country, factor, score_1_to_5
- Risk assessment factors (1=Low Risk, 5=High Risk)

### External Data Sources:
- **yfinance**: Competitor stock data and market indices
- Automatically handles connection issues with synthetic data fallback

## ⚙️ Configuration

Edit the configuration in `market_entry_dashboard.py`:

```python
custom_config = {
    'target_company': 'Your Company Name',
    'industry': 'Your Industry',
    'target_country': 'Target Market',
    'competitor_tickers': ['TICKER1', 'TICKER2'],  # Stock tickers
    'market_index_ticker': '^INDEX',  # Market index
    'forecast_horizon': 5,  # Years to project
    'discount_rate': 0.12,  # For NPV calculation
    'base_year': 2024
}
```

## 📈 Outputs

### Excel Model Sheets:
1. **Executive Summary** - Key metrics and recommendations
2. **Macro Indicators** - Economic data and trends
3. **Market Size** - TAM/SAM/SOM projections
4. **Competitors** - Performance analysis
5. **Customer Segments** - Target audience analysis
6. **Financial Model** - Revenue and profitability projections
7. **Scenarios** - Conservative/Base/Aggressive cases

### PowerPoint Presentation:
1. **Title Slide** - Project overview
2. **Executive Summary** - Key findings and recommendation
3. **Market Overview** - Economic fundamentals
4. **Competitor Landscape** - Competitive analysis
5. **Financial Projections** - Revenue and NPV scenarios
6. **Risk Assessment** - Risk factors and mitigation
7. **Recommendation** - Go/No-Go decision with rationale

### Generated Charts:
- `market_projections.png` - Market size scenarios
- `financial_projections.png` - Revenue/EBITDA and NPV comparison
- `competitor_analysis.png` - Competitor performance metrics
- `risk_assessment.png` - Risk factor visualization

## 🛠️ Features

### Data Integration:
- **Real-time data** from yfinance for competitor analysis
- **Local CSV data** for macro, market, customer, and risk inputs
- **Graceful fallback** to synthetic data if external sources fail

### Financial Modeling:
- **Three scenarios**: Conservative, Base, Aggressive
- **NPV/DCF analysis** with configurable discount rates
- **Market sizing**: TAM/SAM/SOM methodology
- **Revenue forecasting** with cost structure modeling

### Professional Outputs:
- **Consulting-style** Excel models with multiple sheets
- **Story-driven** PowerPoint presentations
- **High-quality** charts and visualizations
- **Clear recommendations** based on quantitative analysis

## 🎯 Use Cases

- **Strategy Consulting** - Market entry assessments
- **Corporate Development** - Investment decisions
- **Business Planning** - Market opportunity evaluation
- **Academic Projects** - Business case studies
- **Startup Analysis** - Market validation

## 📝 Example Data

The project includes sample data for Vietnam, Thailand, and Indonesia e-commerce markets. You can replace with your own data following the same structure.

## 🔧 Customization

### Adding New Countries:
1. Add rows to each CSV file with new country data
2. Update `target_country` in configuration

### Changing Industry:
1. Update `industry` in configuration
2. Modify market_size.csv with relevant category data
3. Adjust competitor tickers for your industry

### Adding Scenarios:
```python
'scenarios': {
    'Your_Scenario': {
        'tam_capture': 1.2,  # TAM multiplier
        'growth_adj': 1.1,   # Growth adjustment
        'som_ramp': [0.1, 0.2, 0.3, 0.4, 0.5]  # Market share ramp
    }
}
```

## 🚨 Error Handling

- **Missing CSV files**: Clear error messages with required file paths
- **yfinance failures**: Automatic fallback to synthetic data
- **Data validation**: Checks for required columns and data types
- **Graceful degradation**: Continues analysis even with partial data

## 📊 Sample Analysis Results

Based on the included sample data, the tool will generate:
- Market entry recommendation (GO/NO-GO)
- 5-year financial projections
- NPV analysis across scenarios
- Risk-adjusted recommendations
- Competitive positioning insights

## 🤝 Contributing

Feel free to extend the tool by:
- Adding new visualization types
- Implementing additional financial metrics
- Creating industry-specific templates
- Enhancing data validation

## 📄 License

This project is for educational and consulting simulation purposes.

---

**Ready to analyze your market entry opportunity? Run the script and get your consulting-grade analysis in minutes!** 🚀
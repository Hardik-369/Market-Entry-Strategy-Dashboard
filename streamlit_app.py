"""
Market Entry Strategy Dashboard - Streamlit UI
A comprehensive web interface for generating market entry analysis reports
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import zipfile
from datetime import datetime, date
import os
from pathlib import Path
import base64

# Import our dashboard class
from market_entry_dashboard import MarketEntryDashboard

# Page configuration
st.set_page_config(
    page_title="Market Entry Strategy Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'dashboard' not in st.session_state:
        st.session_state.dashboard = None
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'config' not in st.session_state:
        st.session_state.config = {}

def create_download_link(file_path, link_text):
    """Create a download link for files"""
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            bytes_data = f.read()
        b64_data = base64.b64encode(bytes_data).decode()
        file_name = os.path.basename(file_path)
        href = f'<a href="data:application/octet-stream;base64,{b64_data}" download="{file_name}">{link_text}</a>'
        return href
    return "File not found"

def display_metrics_cards(metrics):
    """Display metrics in cards format"""
    cols = st.columns(len(metrics))
    for i, (label, value, delta) in enumerate(metrics):
        with cols[i]:
            st.metric(label=label, value=value, delta=delta)

def create_config_sidebar():
    """Create configuration sidebar"""
    st.sidebar.markdown("## 🎯 Configuration")
    
    config = {}
    
    # Company Information
    st.sidebar.markdown("### Company Details")
    config['target_company'] = st.sidebar.text_input(
        "Target Company", 
        value="TechCorp Inc.",
        help="Name of the company planning market entry"
    )
    
    config['industry'] = st.sidebar.selectbox(
        "Industry",
        ["E-commerce Technology", "FinTech", "HealthTech", "EdTech", "RetailTech", "Other"],
        help="Industry sector for market entry"
    )
    
    if config['industry'] == "Other":
        config['industry'] = st.sidebar.text_input("Custom Industry", value="Technology")
    
    # Market Information
    st.sidebar.markdown("### Market Details")
    config['target_country'] = st.sidebar.selectbox(
        "Target Country",
        ["Vietnam", "Thailand", "Indonesia", "Philippines", "Malaysia", "Singapore"],
        help="Target market country"
    )
    
    # Financial Parameters
    st.sidebar.markdown("### Financial Settings")
    config['forecast_horizon'] = st.sidebar.slider(
        "Forecast Horizon (Years)",
        min_value=3, max_value=10, value=5,
        help="Number of years to project"
    )
    
    config['discount_rate'] = st.sidebar.slider(
        "Discount Rate (%)",
        min_value=5.0, max_value=20.0, value=12.0, step=0.5,
        help="Discount rate for NPV calculation"
    ) / 100
    
    config['base_year'] = st.sidebar.number_input(
        "Base Year",
        min_value=2020, max_value=2030, value=2024,
        help="Starting year for projections"
    )
    
    # Competitor Settings
    st.sidebar.markdown("### Competitor Analysis")
    
    # Predefined ticker lists by industry
    industry_tickers = {
        "E-commerce Technology": ["SHOP", "AMZN", "BABA", "SE"],
        "FinTech": ["PYPL", "SQ", "ADYEY", "MELI"],
        "HealthTech": ["VEEV", "TDOC", "DXCM", "ISRG"],
        "EdTech": ["CHGG", "2U", "STRA", "BOXL"],
        "RetailTech": ["SHOP", "MELI", "CPNG", "PDD"]
    }
    
    default_tickers = industry_tickers.get(config['industry'], ["AAPL", "GOOGL", "MSFT", "AMZN"])
    
    config['competitor_tickers'] = st.sidebar.multiselect(
        "Competitor Tickers",
        options=["SHOP", "AMZN", "BABA", "SE", "PYPL", "SQ", "GOOGL", "MSFT", "AAPL", "META", "NFLX", "TSLA"],
        default=default_tickers,
        help="Stock tickers for competitor analysis"
    )
    
    # Market index based on country
    market_indices = {
        "Vietnam": "^VNINDEX",
        "Thailand": "^SET.BK", 
        "Indonesia": "^JKSE",
        "Philippines": "^PSEi",
        "Malaysia": "^KLSE",
        "Singapore": "^STI"
    }
    
    config['market_index_ticker'] = market_indices.get(config['target_country'], "^VNINDEX")
    
    # Scenario Settings
    st.sidebar.markdown("### Scenario Parameters")
    
    scenario_preset = st.sidebar.selectbox(
        "Scenario Preset",
        ["Conservative", "Balanced", "Aggressive", "Custom"],
        index=1
    )
    
    if scenario_preset == "Custom":
        st.sidebar.markdown("**Conservative Scenario**")
        cons_tam = st.sidebar.slider("TAM Capture", 0.1, 2.0, 0.5, 0.1, key="cons_tam")
        cons_growth = st.sidebar.slider("Growth Adjustment", 0.5, 1.5, 0.8, 0.1, key="cons_growth")
        
        st.sidebar.markdown("**Base Scenario**")
        base_tam = st.sidebar.slider("TAM Capture", 0.1, 2.0, 1.0, 0.1, key="base_tam")
        base_growth = st.sidebar.slider("Growth Adjustment", 0.5, 1.5, 1.0, 0.1, key="base_growth")
        
        st.sidebar.markdown("**Aggressive Scenario**")
        agg_tam = st.sidebar.slider("TAM Capture", 0.1, 2.0, 1.5, 0.1, key="agg_tam")
        agg_growth = st.sidebar.slider("Growth Adjustment", 0.5, 1.5, 1.2, 0.1, key="agg_growth")
    else:
        scenario_configs = {
            "Conservative": {"cons": (0.5, 0.8), "base": (0.8, 0.9), "agg": (1.0, 1.0)},
            "Balanced": {"cons": (0.5, 0.8), "base": (1.0, 1.0), "agg": (1.5, 1.2)},
            "Aggressive": {"cons": (0.8, 0.9), "base": (1.2, 1.1), "agg": (1.8, 1.3)}
        }
        (cons_tam, cons_growth), (base_tam, base_growth), (agg_tam, agg_growth) = scenario_configs[scenario_preset].values()
    
    config['scenarios'] = {
        'Conservative': {'tam_capture': cons_tam, 'growth_adj': cons_growth, 'som_ramp': [0.1, 0.15, 0.2, 0.22, 0.25]},
        'Base': {'tam_capture': base_tam, 'growth_adj': base_growth, 'som_ramp': [0.2, 0.35, 0.5, 0.6, 0.7]},
        'Aggressive': {'tam_capture': agg_tam, 'growth_adj': agg_growth, 'som_ramp': [0.3, 0.5, 0.7, 0.85, 1.0]}
    }
    
    return config

def upload_data_section():
    """Handle data upload section"""
    st.markdown("### 📊 Data Upload (Optional)")
    st.info("You can upload your own CSV files or use the provided sample data.")
    
    uploaded_files = {}
    file_descriptions = {
        'macro_gdp.csv': 'Macroeconomic data (GDP, growth rates)',
        'market_size.csv': 'Market size data by category/year',
        'customers.csv': 'Customer segment data',
        'risks.csv': 'Risk assessment factors'
    }
    
    cols = st.columns(2)
    for i, (filename, description) in enumerate(file_descriptions.items()):
        with cols[i % 2]:
            uploaded_file = st.file_uploader(
                f"{filename}",
                type=['csv'],
                help=description,
                key=f"upload_{filename}"
            )
            if uploaded_file:
                uploaded_files[filename] = uploaded_file
    
    return uploaded_files

def save_uploaded_files(uploaded_files):
    """Save uploaded files to data directory"""
    for filename, file_obj in uploaded_files.items():
        filepath = f"data/{filename}"
        with open(filepath, "wb") as f:
            f.write(file_obj.getbuffer())
        st.success(f"✅ Uploaded {filename}")

def run_analysis(config, uploaded_files):
    """Run the market entry analysis"""
    try:
        # Save uploaded files if any
        if uploaded_files:
            save_uploaded_files(uploaded_files)
        
        # Initialize dashboard with config
        with st.spinner("🚀 Initializing Market Entry Dashboard..."):
            dashboard = MarketEntryDashboard(config)
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Data Ingestion
        status_text.text("📊 Loading data sources...")
        dashboard.data_ingestion()
        progress_bar.progress(20)
        
        # Step 2: Competitor Analysis
        status_text.text("🏢 Analyzing competitor landscape...")
        dashboard.competitor_analysis()
        progress_bar.progress(40)
        
        # Step 3: Financial Modeling
        status_text.text("💰 Building financial model...")
        dashboard.financial_model()
        progress_bar.progress(60)
        
        # Step 4: Generate Charts
        status_text.text("📊 Generating charts...")
        dashboard.generate_charts()
        progress_bar.progress(80)
        
        # Step 5: Build Outputs
        status_text.text("📋 Building Excel model...")
        dashboard.build_excel()
        progress_bar.progress(90)
        
        status_text.text("📑 Creating PowerPoint presentation...")
        dashboard.build_ppt()
        progress_bar.progress(100)
        
        status_text.text("✅ Analysis Complete!")
        
        return dashboard
        
    except Exception as e:
        st.error(f"❌ Error during analysis: {str(e)}")
        return None

def display_results(dashboard):
    """Display analysis results"""
    if not dashboard or not hasattr(dashboard, 'model_results'):
        st.error("No analysis results available")
        return
    
    st.markdown("## 📈 Analysis Results")
    
    # Key Metrics
    base_scenario = dashboard.model_results.get('Base', {})
    if base_scenario:
        total_revenue = sum(base_scenario.get('revenue', [0]))
        npv = base_scenario.get('npv', 0)
        recommendation = "🟢 GO" if npv > 0 else "🔴 NO-GO"
        
        metrics = [
            ("5-Year Revenue", f"${total_revenue:.1f}M", None),
            ("NPV", f"${npv:.1f}M", None),
            ("Recommendation", recommendation, None)
        ]
        display_metrics_cards(metrics)
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Charts", "💰 Financials", "🏢 Competitors", "⚠️ Risks", "📥 Downloads"])
    
    with tab1:
        display_charts_tab(dashboard)
    
    with tab2:
        display_financials_tab(dashboard)
    
    with tab3:
        display_competitors_tab(dashboard)
    
    with tab4:
        display_risks_tab(dashboard)
    
    with tab5:
        display_downloads_tab(dashboard)

def display_charts_tab(dashboard):
    """Display charts tab"""
    st.markdown("### 📊 Interactive Charts")
    
    # Market Projections Chart
    if dashboard.model_results:
        fig_market = go.Figure()
        
        for scenario, data in dashboard.model_results.items():
            fig_market.add_trace(go.Scatter(
                x=data['years'],
                y=data['tam'],
                mode='lines+markers',
                name=f'{scenario} - TAM',
                line=dict(width=3)
            ))
            
            fig_market.add_trace(go.Scatter(
                x=data['years'],
                y=data['som'],
                mode='lines+markers',
                name=f'{scenario} - SOM',
                line=dict(dash='dash', width=2)
            ))
        
        fig_market.update_layout(
            title="Market Size Projections by Scenario",
            xaxis_title="Year",
            yaxis_title="Market Size (USD Million)",
            hovermode='x unified',
            height=500
        )
        
        st.plotly_chart(fig_market, use_container_width=True)
    
    # Financial Projections
    if 'Base' in dashboard.model_results:
        base_data = dashboard.model_results['Base']
        
        fig_financial = make_subplots(
            rows=1, cols=2,
            subplot_titles=("Revenue & EBITDA", "NPV Comparison"),
            specs=[[{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Revenue and EBITDA
        fig_financial.add_trace(
            go.Bar(x=base_data['years'], y=base_data['revenue'], name='Revenue', opacity=0.7),
            row=1, col=1
        )
        fig_financial.add_trace(
            go.Bar(x=base_data['years'], y=base_data['ebitda'], name='EBITDA', opacity=0.7),
            row=1, col=1
        )
        
        # NPV Comparison
        scenarios = list(dashboard.model_results.keys())
        npv_values = [dashboard.model_results[s]['npv'] for s in scenarios]
        colors = ['red', 'blue', 'green'][:len(scenarios)]
        
        fig_financial.add_trace(
            go.Bar(x=scenarios, y=npv_values, name='NPV', marker_color=colors, opacity=0.7),
            row=1, col=2
        )
        
        fig_financial.update_layout(height=500, showlegend=True)
        fig_financial.update_xaxes(title_text="Year", row=1, col=1)
        fig_financial.update_xaxes(title_text="Scenario", row=1, col=2)
        fig_financial.update_yaxes(title_text="USD Million", row=1, col=1)
        fig_financial.update_yaxes(title_text="NPV (USD Million)", row=1, col=2)
        
        st.plotly_chart(fig_financial, use_container_width=True)

def display_financials_tab(dashboard):
    """Display financial projections tab"""
    st.markdown("### 💰 Financial Projections")
    
    if dashboard.model_results:
        # Scenario comparison table
        scenario_summary = []
        for scenario, data in dashboard.model_results.items():
            scenario_summary.append({
                'Scenario': scenario,
                'Total Revenue (5Y)': f"${sum(data.get('revenue', [0])):.1f}M",
                'Average EBITDA': f"${np.mean(data.get('ebitda', [0])):.1f}M",
                'NPV': f"${data.get('npv', 0):.1f}M",
                'ROI': f"{(data.get('npv', 0) / max(sum(data.get('revenue', [1])), 1) * 100):.1f}%"
            })
        
        df_summary = pd.DataFrame(scenario_summary)
        st.dataframe(df_summary, use_container_width=True)
        
        # Detailed projections
        st.markdown("#### Detailed Base Case Projections")
        if 'Base' in dashboard.model_results:
            base_data = dashboard.model_results['Base']
            detailed_df = pd.DataFrame({
                'Year': base_data['years'],
                'TAM (USD M)': [f"{x:.1f}" for x in base_data['tam']],
                'SAM (USD M)': [f"{x:.1f}" for x in base_data['sam']],
                'SOM (USD M)': [f"{x:.1f}" for x in base_data['som']],
                'Revenue (USD M)': [f"{x:.1f}" for x in base_data['revenue']],
                'EBITDA (USD M)': [f"{x:.1f}" for x in base_data['ebitda']],
                'Free Cash Flow (USD M)': [f"{x:.1f}" for x in base_data['free_cash_flow']]
            })
            st.dataframe(detailed_df, use_container_width=True)

def display_competitors_tab(dashboard):
    """Display competitor analysis tab"""
    st.markdown("### 🏢 Competitor Analysis")
    
    if 'competitor_metrics' in dashboard.data and not dashboard.data['competitor_metrics'].empty:
        comp_data = dashboard.data['competitor_metrics']
        
        # Competitor metrics table
        st.dataframe(comp_data.round(2), use_container_width=True)
        
        # Competitor performance chart
        fig_comp = make_subplots(
            rows=1, cols=2,
            subplot_titles=("YTD Returns (%)", "Volatility (%)"),
        )
        
        fig_comp.add_trace(
            go.Bar(x=comp_data.index, y=comp_data['ytd_return'], name='YTD Return'),
            row=1, col=1
        )
        
        fig_comp.add_trace(
            go.Bar(x=comp_data.index, y=comp_data['volatility'], name='Volatility', marker_color='orange'),
            row=1, col=2
        )
        
        fig_comp.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_comp, use_container_width=True)
    else:
        st.info("No competitor data available for analysis.")

def display_risks_tab(dashboard):
    """Display risk assessment tab"""
    st.markdown("### ⚠️ Risk Assessment")
    
    if 'risks' in dashboard.data:
        risk_data = dashboard.data['risks'][
            dashboard.data['risks']['country'] == dashboard.config['target_country']
        ]
        
        if not risk_data.empty:
            # Risk assessment chart
            fig_risk = px.bar(
                risk_data,
                x='score_1_to_5',
                y='factor',
                orientation='h',
                title=f"Risk Assessment - {dashboard.config['target_country']}",
                labels={'score_1_to_5': 'Risk Score (1=Low, 5=High)', 'factor': 'Risk Factor'},
                color='score_1_to_5',
                color_continuous_scale='RdYlGn_r'
            )
            fig_risk.update_layout(height=400)
            st.plotly_chart(fig_risk, use_container_width=True)
            
            # Risk summary
            avg_risk = risk_data['score_1_to_5'].mean()
            risk_level = "Low" if avg_risk < 2.5 else "Medium" if avg_risk < 3.5 else "High"
            
            st.markdown(f"**Overall Risk Level:** {risk_level} ({avg_risk:.1f}/5.0)")
            
            # Risk factors table
            st.dataframe(risk_data[['factor', 'score_1_to_5']], use_container_width=True)
        else:
            st.info("No risk data available for the selected country.")

def display_downloads_tab(dashboard):
    """Display downloads tab"""
    st.markdown("### 📥 Download Results")
    
    # Check for generated files
    excel_file = "outputs/market_entry_model.xlsx"
    ppt_file = "outputs/market_entry_recommendation.pptx"
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Excel Model")
        if os.path.exists(excel_file):
            with open(excel_file, "rb") as f:
                st.download_button(
                    label="📊 Download Excel Model",
                    data=f.read(),
                    file_name="market_entry_model.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        else:
            st.warning("Excel file not found")
    
    with col2:
        st.markdown("#### 📑 PowerPoint Deck")
        if os.path.exists(ppt_file):
            with open(ppt_file, "rb") as f:
                st.download_button(
                    label="📑 Download PowerPoint",
                    data=f.read(),
                    file_name="market_entry_recommendation.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )
        else:
            st.warning("PowerPoint file not found")
    
    # Charts download
    st.markdown("#### 📈 Charts")
    chart_files = [
        "figures/market_projections.png",
        "figures/financial_projections.png", 
        "figures/competitor_analysis.png",
        "figures/risk_assessment.png"
    ]
    
    available_charts = [f for f in chart_files if os.path.exists(f)]
    
    if available_charts:
        # Create a zip file with all charts
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for chart_file in available_charts:
                zip_file.write(chart_file, os.path.basename(chart_file))
        
        st.download_button(
            label="📈 Download All Charts (ZIP)",
            data=zip_buffer.getvalue(),
            file_name="market_entry_charts.zip",
            mime="application/zip"
        )
    else:
        st.warning("No charts available for download")

def main():
    """Main application function"""
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">📊 Market Entry Strategy Dashboard</div>', unsafe_allow_html=True)
    st.markdown("### Generate comprehensive market entry analysis with financial projections, competitor analysis, and strategic recommendations")
    
    # Sidebar configuration
    config = create_config_sidebar()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Data upload section
        uploaded_files = upload_data_section()
        
        # Analysis button
        if st.button("🚀 Run Market Entry Analysis", type="primary", use_container_width=True):
            with st.spinner("Running analysis..."):
                dashboard = run_analysis(config, uploaded_files)
                if dashboard:
                    st.session_state.dashboard = dashboard
                    st.session_state.analysis_complete = True
                    st.session_state.config = config
                    st.success("✅ Analysis completed successfully!")
                    st.rerun()
    
    with col2:
        # Configuration summary
        st.markdown("#### 📋 Current Configuration")
        st.markdown(f"**Company:** {config['target_company']}")
        st.markdown(f"**Industry:** {config['industry']}")
        st.markdown(f"**Target Market:** {config['target_country']}")
        st.markdown(f"**Forecast Horizon:** {config['forecast_horizon']} years")
        st.markdown(f"**Discount Rate:** {config['discount_rate']:.1%}")
        st.markdown(f"**Competitors:** {', '.join(config['competitor_tickers'][:3])}{'...' if len(config['competitor_tickers']) > 3 else ''}")
    
    # Display results if analysis is complete
    if st.session_state.analysis_complete and st.session_state.dashboard:
        st.markdown("---")
        display_results(st.session_state.dashboard)
    
    # Footer
    st.markdown("---")
    st.markdown("*Built with Streamlit • Market Entry Strategy Dashboard • Data-driven insights for strategic decisions*")

if __name__ == "__main__":
    main()
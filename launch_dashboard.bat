@echo off
echo 🏢 Market Entry Strategy Dashboard
echo ==================================================
echo.
echo 📦 Installing dependencies...
pip install -r requirements.txt
echo.
echo 🚀 Launching Streamlit Dashboard...
echo 📝 The web interface will open in your browser
echo 🔗 URL: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo ==================================================
echo.

streamlit run streamlit_app.py --server.port 8501

pause
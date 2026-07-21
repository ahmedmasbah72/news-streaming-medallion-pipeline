docker-compose up -d
docker compose -p archi2 up -d
python producer_rss.py
python consumer_news.py
python silver_processor.py
python gold_processor.py
streamlit run dashboard.py
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD exec streamlit run app/app.py --server.port=$PORT --server.address=0.0.0.0

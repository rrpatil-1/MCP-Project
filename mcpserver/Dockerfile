FROM python:3.12-slim

WORKDIR /app

#install uv for packer management
RUN pip install uv

#copy requirements file
COPY requirements.txt .

#install dependencies using uv
RUN  uv venv
RUN uv pip install -r requirements.txt

#copy application code
COPY server.py .
COPY client-sse.py .

#EXpose the port
EXPOSE 8000

#cmd to run server
CMD ["uv","run","server.py"]
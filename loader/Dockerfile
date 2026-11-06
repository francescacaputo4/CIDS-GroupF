FROM python:3.12-slim 
#The above line specifies the base image for the Docker image. In this case, it is using the official Python 3.12 slim image, which is a lightweight version of Python.
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "dataSetLoaderExp.py"]
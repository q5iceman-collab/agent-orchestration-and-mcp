FROM python:3.12-slim
WORKDIR /lab
COPY sandbox.py defended.py ./
RUN chown -R nobody /lab
USER nobody
CMD ["python", "defended.py"]

FROM python:3.12-alpine
COPY boxes.py /app/boxes.py
USER 65534:65534
ENTRYPOINT ["python", "-B", "/app/boxes.py"]
CMD ["smoke"]

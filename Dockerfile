FROM python:3.12-slim
WORKDIR /app
COPY triage/ triage/
COPY examples/ examples/
USER 65534:65534
ENTRYPOINT ["python", "-m", "triage"]
CMD ["analyze", "examples/catalog-drift.json", "--format", "markdown"]

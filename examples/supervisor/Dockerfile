FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
COPY dist/sdlc_framework_local-43.23.0-py3-none-any.whl /tmp/
RUN pip install --no-index --no-deps /tmp/*.whl && rm /tmp/*.whl
ENV SDLC_STATE_DIR=/state PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
WORKDIR /project
ENTRYPOINT ["sdlc","--root","/project"]
CMD ["ai","help"]

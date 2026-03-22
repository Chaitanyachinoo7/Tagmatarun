#!/usr/bin/env bash
set -euo pipefail
mkdir -p ~/.streamlit
printf '[general]\nemail = ""\n' > ~/.streamlit/credentials.toml
source ~/.venvs/movie_faster/bin/activate
cd /mnt/c/Users/Chimappa/movie_faster
streamlit run streamlit_app/app.py --server.port 8501

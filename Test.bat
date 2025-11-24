#!/bin/bash

cd frontend
call npm run build
cd ..
call docker build -t dashboard .

:: docker run -p 8000:8000 dashboard
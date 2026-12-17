pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                bat '''
                    py -m venv .venv-ci
                    if errorlevel 1 exit /b 1

                    .venv-ci\\Scripts\\python.exe -m pip install -r requirements.txt
                    if errorlevel 1 exit /b 1

                    .venv-ci\\Scripts\\python.exe -m compileall -q app.py
                    if errorlevel 1 exit /b 1

                    echo Preparacion y comprobacion del codigo completadas.
                '''
            }
        }

        stage('Test') {
            steps {
                bat '''
                    .venv-ci\\Scripts\\python.exe -m unittest discover -s tests -v
                    if errorlevel 1 exit /b 1
                '''
            }
        }
    }
}
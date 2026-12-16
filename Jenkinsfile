pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                bat '''
                    py -m venv .venv-ci
                    call .venv-ci\\Scripts\\python.exe -m pip install -r requirements.txt
                    if errorlevel 1 exit /b 1
                '''
            }
        }
    }
}
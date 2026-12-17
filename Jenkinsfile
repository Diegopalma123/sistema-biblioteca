pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {
        stage('Build') {
            steps {
                bat '''
                    @echo off

                    py -m venv .venv-ci
                    if errorlevel 1 exit /b 1

                    .venv-ci\\Scripts\\python.exe -m pip install -r requirements.txt
                    if errorlevel 1 exit /b 1

                    .venv-ci\\Scripts\\python.exe -m compileall -q app.py scripts
                    if errorlevel 1 exit /b 1

                    echo Preparacion del proyecto completada.
                '''
            }
        }

        stage('Test') {
            steps {
                bat '''
                    @echo off

                    .venv-ci\\Scripts\\python.exe -m unittest discover -s tests -v
                    if errorlevel 1 exit /b 1
                '''
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'render-deploy-hook',
                        variable: 'RENDER_DEPLOY_HOOK'
                    ),
                    string(
                        credentialsId: 'render-api-key',
                        variable: 'RENDER_API_KEY'
                    )
                ]) {
                    bat '''
                        @echo off

                        .venv-ci\\Scripts\\python.exe scripts\\deploy_render.py
                        if errorlevel 1 exit /b 1
                    '''
                }
            }
        }
    }
}
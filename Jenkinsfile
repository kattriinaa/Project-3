// Потрібні плагіни Jenkins: Pipeline, Docker Pipeline, Allure Jenkins Plugin.
// На агенті має бути встановлений Docker.
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        IMAGE = "techstore-tests:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Lint (PEP8)') {
            steps {
                sh 'docker build -t $IMAGE .'
                sh 'docker run --rm $IMAGE flake8 .'
            }
        }

        stage('Run tests') {
            steps {
                sh 'mkdir -p reports'
                sh '''
                    docker run --rm \
                        -v "$WORKSPACE/reports:/app/reports" \
                        $IMAGE pytest
                '''
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   jdk: '',
                   results: [[path: 'reports/allure-results']]
            sh 'docker rmi $IMAGE || true'
        }
    }
}

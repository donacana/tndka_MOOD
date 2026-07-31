pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '5'))
    }

    environment {
        APP_DIR = '/home/ubuntu/n8n_mood_curator_complete/n8n-mood-curator'
        COMPOSE_PARALLEL_LIMIT = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Check Project') {
            steps {
                sh '''
                    echo "===== 프로젝트 파일 확인 ====="
                    ls -la

                    if [ -f docker-compose.yml ]; then
                        echo "docker-compose.yml 발견"
                    elif [ -f compose.yml ]; then
                        echo "compose.yml 발견"
                    elif [ -f compose.yaml ]; then
                        echo "compose.yaml 발견"
                    else
                        echo "Docker Compose 파일이 없습니다."
                        exit 1
                    fi
                '''
            }
        }

        stage('Copy Files') {
            steps {
                sh '''
                    echo "===== 배포 폴더로 파일 복사 ====="

                    mkdir -p "${APP_DIR}"

                    rsync -rv --delete \
  --no-times \
  --omit-dir-times \
  --no-perms \
  --no-owner \
  --no-group \
                      --exclude='.git/' \
                      --exclude='.env' \
                      --exclude='backend/.venv/' \
                      --exclude='frontend/node_modules/' \
                      --exclude='node_modules/' \
                      --exclude='__pycache__/' \
                      --exclude='.idea/' \
                      --exclude='postgres_data/' \
                      --exclude='n8n_data/' \
                      --exclude='uploads/' \
                      ./ "${APP_DIR}/"

                    if [ ! -f "${APP_DIR}/.env" ]; then
                        echo "${APP_DIR}/.env 파일이 없습니다."
                        echo "기존 프로젝트 폴더에 .env 파일을 만들어야 합니다."
                        exit 1
                    fi
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    set -e

                    cd "${APP_DIR}"

                    echo "===== Compose 설정 검사 ====="
                    docker compose config > /dev/null

                    echo "===== 메모리 확보를 위해 n8n 임시 정지 ====="
                    docker compose stop n8n || true

                    echo "===== Docker 이미지 순차 빌드 ====="
                    docker compose build
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    set -e

                    cd "${APP_DIR}"

                    echo "===== 컨테이너 실행 ====="
                    docker compose up -d --remove-orphans

                    echo "===== 컨테이너 상태 ====="
                    docker compose ps
                '''
            }
        }
    }

    post {
        success {
            echo 'Jenkins 배포 성공'
        }

        failure {
            echo 'Jenkins 배포 실패. Console Output을 확인하세요.'
        }
    }
}

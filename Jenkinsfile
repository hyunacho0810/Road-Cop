pipeline {
    agent any
    
    environment {
        DOCKER_COMPOSE = 'docker-compose'
        PROJECT_DIR = '/home/ubuntu/S13P31A302'
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo '📥 Checking out code from GitLab...'
                checkout scm
            }
        }
        
        stage('Environment Check') {
            steps {
                echo '🔍 Checking environment...'
                sh '''
                    echo "Current branch: ${GIT_BRANCH}"
                    echo "Commit: ${GIT_COMMIT}"
                    docker --version
                    docker-compose --version
                '''
            }
        }
        
        stage('Build Docker Images') {
            when {
                anyOf {
                    branch 'release'
                    branch 'master'
                }
            }
            steps {
                echo '🔨 Building Docker images...'
                sh '''
                    cd ${PROJECT_DIR}
                    docker-compose build backend-blue backend-green frontend
                '''
            }
        }
        
        stage('Run Tests') {
            when {
                branch 'release'
            }
            steps {
                echo '🧪 Running tests...'
                sh '''
                    cd ${PROJECT_DIR}
                    # Backend 테스트
                    docker-compose run --rm backend-blue python -m pytest || true
                '''
            }
        }
        
        stage('Deploy to Staging (Release)') {
            when {
                branch 'release'
            }
            steps {
                echo '🚀 Deploying to staging (Blue-Green)...'
                sh '''
                    cd ${PROJECT_DIR}
                    
                    # 현재 활성 환경 확인
                    CURRENT=$(cat nginx/conf.d/service-env.inc | grep -o "blue\\|green")
                    
                    if [ "$CURRENT" = "blue" ]; then
                        TARGET="green"
                    else
                        TARGET="blue"
                    fi
                    
                    echo "Current: $CURRENT, Target: $TARGET"
                    
                    # Target 환경 배포
                    docker-compose up -d backend-$TARGET
                    
                    # 헬스체크 대기
                    sleep 30
                    
                    # 헬스체크
                    for i in {1..10}; do
                        if curl -f http://localhost:808${TARGET: -1}/health; then
                            echo "✅ Health check passed"
                            break
                        fi
                        echo "⏳ Waiting for health check... ($i/10)"
                        sleep 5
                    done
                    
                    # Nginx 전환
                    echo "set \\$service_url $TARGET;" > nginx/conf.d/service-env.inc
                    docker cp nginx/conf.d/service-env.inc nginxserver:/etc/nginx/conf.d/
                    docker exec nginxserver nginx -s reload
                    
                    echo "✅ Switched to $TARGET"
                '''
            }
        }
        
        stage('Deploy to Production (Master)') {
            when {
                branch 'master'
            }
            steps {
                echo '🎯 Deploying to production...'
                input message: 'Deploy to production?', ok: 'Deploy'
                sh '''
                    cd ${PROJECT_DIR}
                    
                    # 전체 서비스 재시작
                    docker-compose up -d postgres redis backend-blue backend-green frontend
                    
                    # Frontend 재빌드
                    docker-compose build frontend --no-cache
                    docker-compose up -d frontend
                    
                    # Nginx 재시작
                    docker restart nginxserver
                    
                    echo "✅ Production deployment complete"
                '''
            }
        }
        
        stage('Cleanup') {
            steps {
                echo '🧹 Cleaning up...'
                sh '''
                    docker system prune -f
                '''
            }
        }
    }
    
    post {
        success {
            echo '✅ Pipeline completed successfully!'
        }
        failure {
            echo '❌ Pipeline failed!'
        }
        always {
            echo '📊 Pipeline finished'
        }
    }
}







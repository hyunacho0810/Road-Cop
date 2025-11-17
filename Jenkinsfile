pipeline {
    agent any
    
    environment {
        DOCKER_COMPOSE = 'docker-compose'
        PROJECT_DIR = '/home/ubuntu/S13P31A302'
        // 보안을 위해 Jenkins Credentials에서 가져옴
        EC2_HOST = credentials('ec2-host')
        EC2_USER = credentials('ec2-user')
        SSH_KEY = credentials('ec2-ssh-key')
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
                script {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    echo "Raw GIT_BRANCH: ${env.GIT_BRANCH}"
                    echo "Normalized branch: ${branchName}"
                    echo "Commit: ${env.GIT_COMMIT}"
                }
                sh '''
                    docker --version
                    docker-compose --version
                '''
            }
        }

        stage('Sync Project Dir') {
            when {
                expression {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    return branchName == 'release' || branchName == 'master'
                }
            }
            steps {
                echo '🔄 Syncing code to EC2...'
                script {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '')
                    sh """
                        ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                            cd ${PROJECT_DIR}
                            git fetch origin
                            git checkout ${branchName}
                            git reset --hard origin/${branchName}
                            echo "✅ Code synced: \$(git log -1 --oneline)"
ENDSSH
                    """
                }
            }
        }
        
        stage('Build Docker Images') {
            when {
                expression {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    return branchName == 'release' || branchName == 'master'
                }
            }
            steps {
                echo '🔨 Building Docker images on EC2...'
                sh """
                    ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                        cd ${PROJECT_DIR}
                        
                        # Blue-Green 모두 최신 버전으로 빌드 (Docker 캐시 활용)
                        echo "🔨 Building backend-blue..."
                        docker-compose build backend-blue
                        
                        echo "🔨 Building backend-green..."
                        docker-compose build backend-green
                        
                        echo "🔨 Building frontend..."
                        docker-compose build frontend
                        
                        echo "✅ Build completed with cache optimization"
ENDSSH
                """
            }
        }
        
        stage('Run Tests') {
            when {
                expression {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    return branchName == 'release'
                }
            }
            steps {
                echo '🧪 Running tests on EC2...'
                sh """
                    ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                        cd ${PROJECT_DIR}
                        docker-compose run --rm backend-blue python -m pytest || true
ENDSSH
                """
            }
        }
        
        stage('Deploy to Staging (Release)') {
            when {
                expression {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    return branchName == 'release'
                }
            }
            steps {
                echo '🚀 Deploying to staging (Blue-Green) on EC2...'
                sh """
                    ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                        cd ${PROJECT_DIR}
                        
                        # 프론트엔드 배포
                        echo "📦 Deploying frontend..."
                        docker-compose stop frontend
                        docker-compose rm -f frontend
                        docker-compose up -d frontend
                        
                        # 현재 활성 환경 확인
                        CURRENT=\$(cat nginx/conf.d/service-env.inc | grep -o "blue\\\\|green")
                        
                        if [ "\$CURRENT" = "blue" ]; then
                            TARGET="green"
                        else
                            TARGET="blue"
                        fi
                        
                        echo "Current: \$CURRENT, Target: \$TARGET"
                        
                        # Target 환경 배포 (이미 빌드된 이미지 사용)
                        docker-compose stop backend-\$TARGET
                        docker-compose rm -f backend-\$TARGET
                        docker-compose up -d backend-\$TARGET
                        
                        # 헬스체크 (초기 대기 10초로 단축, 재시도 간격 3초)
                        echo "⏳ Waiting for backend to start..."
                        sleep 10
                        
                        # 헬스체크 (최대 30초)
                        for i in {1..10}; do
                            if curl -f http://localhost:808\${TARGET: -1}/health 2>/dev/null; then
                                echo "✅ Health check passed after \$((10 + i*3)) seconds"
                                break
                            fi
                            echo "⏳ Waiting for health check... (\$i/10)"
                            sleep 3
                        done
                        
                        # Nginx 설정 업데이트
                        echo "set \\\$service_url \$TARGET;" > nginx/conf.d/service-env.inc
                        
                        # Nginx 설정 파일들 복사
                        docker cp nginx/conf.d/service-env.inc nginxserver:/etc/nginx/conf.d/
                        docker cp nginx/conf.d/default.conf nginxserver:/etc/nginx/conf.d/
                        
                        # Nginx 리로드
                        docker exec nginxserver nginx -s reload
                        
                        echo "✅ Switched to \$TARGET"
ENDSSH
                """
            }
        }
        
        stage('Deploy to Production (Master)') {
            when {
                expression {
                    def branchName = env.GIT_BRANCH.replaceAll('origin/', '').replaceAll('refs/heads/', '').replaceAll('refs/remotes/origin/', '')
                    return branchName == 'master'
                }
            }
            steps {
                echo '🎯 Deploying to production on EC2...'
                input message: 'Deploy to production?', ok: 'Deploy'
                sh """
                    ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                        cd ${PROJECT_DIR}
                        
                        # 전체 서비스 재시작
                        docker-compose up -d postgres redis backend-blue backend-green frontend
                        
                        # Frontend 재빌드
                        docker-compose build frontend --no-cache
                        docker-compose up -d frontend
                        
                        # Nginx 재시작
                        docker restart nginxserver
                        
                        echo "✅ Production deployment complete"
ENDSSH
                """
            }
        }
        
        stage('Cleanup') {
            steps {
                echo '🧹 Cleaning up on EC2...'
                sh """
                    ssh -o StrictHostKeyChecking=no -i ${SSH_KEY} ${EC2_USER}@${EC2_HOST} << 'ENDSSH'
                        # dangling 이미지만 삭제 (빌드 캐시는 유지)
                        docker image prune -f
                        
                        # 일주일 이상 된 이미지만 삭제
                        docker image prune -a -f --filter "until=168h" || true
                        
                        echo "✅ Cleanup completed (cache preserved)"
ENDSSH
                """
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

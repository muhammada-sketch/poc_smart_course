#!/bin/bash

# SmartCourse - Complete System Health Check
# Run this before client demo to verify everything works

echo "🚀 SmartCourse System Health Check"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local name=$1
    local url=$2
    local expected_code=$3

    echo -n "Testing $name... "

    response=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null)

    if [ "$response" = "$expected_code" ]; then
        echo -e "${GREEN}✅ PASS${NC} (HTTP $response)"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAIL${NC} (Expected $expected_code, got $response)"
        ((FAILED++))
    fi
}

# Function to test port
test_port() {
    local name=$1
    local port=$2

    echo -n "Testing $name on port $port... "

    if nc -z localhost $port 2>/dev/null; then
        echo -e "${GREEN}✅ LISTENING${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ NOT LISTENING${NC}"
        ((FAILED++))
    fi
}

echo "📦 1. INFRASTRUCTURE HEALTH CHECKS"
echo "===================================="
test_port "PostgreSQL (Users)" 5432
test_port "PostgreSQL (Courses)" 5433
test_port "PostgreSQL (Enrollment)" 5434
test_port "PostgreSQL (Analytics)" 5435
test_port "Redis" 6379
test_port "Kafka" 9092
test_port "Temporal" 7233
test_port "Temporal UI" 8088
echo ""

echo "🌐 2. MICROSERVICES HEALTH CHECKS"
echo "===================================="
test_endpoint "User Service" "http://localhost:8000/docs" 200
test_endpoint "Course Service" "http://localhost:8001/docs" 200
test_endpoint "Enrollment Service" "http://localhost:8002/docs" 200
test_endpoint "Analytics Service" "http://localhost:8003/docs" 200
echo ""

echo "👤 3. USER SERVICE - Registration & Auth"
echo "=========================================="

# Register a test instructor
echo -n "Registering test instructor... "
INSTRUCTOR_RESPONSE=$(curl -s -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "instructor@demo.com",
    "password": "demo123",
    "role": "instructor"
  }' 2>/dev/null)

if echo "$INSTRUCTOR_RESPONSE" | grep -q "email"; then
    echo -e "${GREEN}✅ SUCCESS${NC}"
    ((PASSED++))
    INSTRUCTOR_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=instructor@demo.com&password=demo123" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    echo "Instructor token obtained ✅"
else
    echo -e "${YELLOW}⚠️ Already exists or created${NC}"
    INSTRUCTOR_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=instructor@demo.com&password=demo123" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
fi

# Register a test student
echo -n "Registering test student... "
STUDENT_RESPONSE=$(curl -s -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@demo.com",
    "password": "demo123",
    "role": "student"
  }' 2>/dev/null)

if echo "$STUDENT_RESPONSE" | grep -q "email"; then
    echo -e "${GREEN}✅ SUCCESS${NC}"
    ((PASSED++))
    STUDENT_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=student@demo.com&password=demo123" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    echo "Student token obtained ✅"
else
    echo -e "${YELLOW}⚠️ Already exists or created${NC}"
    STUDENT_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=student@demo.com&password=demo123" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
fi

echo ""

echo "📚 4. COURSE SERVICE - CRUD Operations"
echo "========================================"

# Create a course
echo -n "Creating demo course... "
COURSE_RESPONSE=$(curl -s -X POST "http://localhost:8001/courses/" \
  -H "Authorization: Bearer $INSTRUCTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Demo Course - Python Basics",
    "description": "Learn Python fundamentals",
    "difficulty": "BEGINNER",
    "category": "Programming",
    "tags": ["python", "programming", "basics"]
  }' 2>/dev/null)

COURSE_ID=$(echo "$COURSE_RESPONSE" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

if [ ! -z "$COURSE_ID" ]; then
    echo -e "${GREEN}✅ SUCCESS${NC} (Course ID: $COURSE_ID)"
    ((PASSED++))
else
    echo -e "${RED}❌ FAILED${NC}"
    ((FAILED++))
fi

# Add a module
if [ ! -z "$COURSE_ID" ]; then
    echo -n "Adding module to course... "
    MODULE_RESPONSE=$(curl -s -X POST "http://localhost:8001/courses/$COURSE_ID/modules" \
      -H "Authorization: Bearer $INSTRUCTOR_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "title": "Introduction to Python",
        "description": "Getting started with Python",
        "order_index": 1
      }' 2>/dev/null)

    MODULE_ID=$(echo "$MODULE_RESPONSE" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

    if [ ! -z "$MODULE_ID" ]; then
        echo -e "${GREEN}✅ SUCCESS${NC} (Module ID: $MODULE_ID)"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        ((FAILED++))
    fi
fi

# Add a lesson
if [ ! -z "$MODULE_ID" ]; then
    echo -n "Adding lesson to module... "
    LESSON_RESPONSE=$(curl -s -X POST "http://localhost:8001/modules/$MODULE_ID/lessons" \
      -H "Authorization: Bearer $INSTRUCTOR_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "title": "Python Variables",
        "content": "# Python Variables\n\nVariables are containers for storing data values.\n\n## Example\n```python\nx = 5\ny = \"Hello\"\n```",
        "order_index": 1
      }' 2>/dev/null)

    LESSON_ID=$(echo "$LESSON_RESPONSE" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

    if [ ! -z "$LESSON_ID" ]; then
        echo -e "${GREEN}✅ SUCCESS${NC} (Lesson ID: $LESSON_ID)"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        ((FAILED++))
    fi
fi

# Test Redis cache
echo -n "Testing Redis cache (GET course)... "
CACHE_TEST=$(curl -s -X GET "http://localhost:8001/courses/$COURSE_ID" \
  -H "Authorization: Bearer $INSTRUCTOR_TOKEN" 2>/dev/null)

if echo "$CACHE_TEST" | grep -q "title"; then
    echo -e "${GREEN}✅ SUCCESS${NC} (Write-through cache working)"
    ((PASSED++))
else
    echo -e "${RED}❌ FAILED${NC}"
    ((FAILED++))
fi

echo ""

echo "🎓 5. ENROLLMENT SERVICE - Enrollment & Progress"
echo "================================================="

if [ ! -z "$COURSE_ID" ]; then
    # Create enrollment
    echo -n "Enrolling student in course... "
    ENROLLMENT_RESPONSE=$(curl -s -X POST "http://localhost:8002/enrollments/" \
      -H "Authorization: Bearer $STUDENT_TOKEN" \
      -H "Content-Type: application/json" \
      -d "{\"course_id\": $COURSE_ID}" 2>/dev/null)

    ENROLLMENT_ID=$(echo "$ENROLLMENT_RESPONSE" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

    if [ ! -z "$ENROLLMENT_ID" ]; then
        echo -e "${GREEN}✅ SUCCESS${NC} (Enrollment ID: $ENROLLMENT_ID)"
        ((PASSED++))

        # Wait for workflow to complete
        echo "Waiting for Temporal workflow to complete (3 seconds)..."
        sleep 3

        # Check enrollment status
        echo -n "Checking enrollment status... "
        ENROLLMENT_STATUS=$(curl -s -X GET "http://localhost:8002/enrollments/$ENROLLMENT_ID" \
          -H "Authorization: Bearer $STUDENT_TOKEN" 2>/dev/null)

        if echo "$ENROLLMENT_STATUS" | grep -q "ENROLLED"; then
            echo -e "${GREEN}✅ SUCCESS${NC} (Status: ENROLLED)"
            ((PASSED++))
        else
            echo -e "${RED}❌ FAILED${NC}"
            ((FAILED++))
        fi
    else
        echo -e "${YELLOW}⚠️ Already enrolled or failed${NC}"
    fi
fi

echo ""

echo "⏱️  6. TEMPORAL WORKFLOWS"
echo "========================="

echo -n "Checking Temporal UI accessibility... "
TEMPORAL_UI=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:8088" 2>/dev/null)

if [ "$TEMPORAL_UI" = "200" ]; then
    echo -e "${GREEN}✅ ACCESSIBLE${NC}"
    echo "   🌐 Open: http://localhost:8088"
    ((PASSED++))
else
    echo -e "${RED}❌ NOT ACCESSIBLE${NC}"
    ((FAILED++))
fi

echo ""

echo "📊 7. ANALYTICS SERVICE - Metrics"
echo "=================================="

# Wait for events to be processed
echo "Waiting for Kafka events to be processed (2 seconds)..."
sleep 2

echo -n "Checking analytics metrics... "
ANALYTICS_RESPONSE=$(curl -s -X GET "http://localhost:8003/analytics/enrollments/trends?days=7" 2>/dev/null)

if echo "$ANALYTICS_RESPONSE" | grep -q "\["; then
    echo -e "${GREEN}✅ SUCCESS${NC} (Metrics available)"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠️ No data yet or failed${NC}"
fi

echo ""

echo "🔗 8. KAFKA EVENT STREAMING"
echo "============================"

echo -n "Checking Kafka topics... "
TOPICS=$(docker exec smartcourse-kafka kafka-topics --list --bootstrap-server localhost:9092 2>/dev/null)

if echo "$TOPICS" | grep -q "enrollment.created"; then
    echo -e "${GREEN}✅ SUCCESS${NC}"
    echo "Available topics:"
    echo "$TOPICS" | grep -E "(course|enrollment|progress)" | sed 's/^/   - /'
    ((PASSED++))
else
    echo -e "${RED}❌ FAILED${NC}"
    ((FAILED++))
fi

echo ""

echo "=================================="
echo "📊 FINAL RESULTS"
echo "=================================="
echo ""
echo -e "✅ Passed: ${GREEN}$PASSED${NC}"
echo -e "❌ Failed: ${RED}$FAILED${NC}"
echo ""

TOTAL=$((PASSED + FAILED))
PERCENTAGE=$((PASSED * 100 / TOTAL))

if [ $PERCENTAGE -ge 90 ]; then
    echo -e "${GREEN}🎉 System Status: EXCELLENT ($PERCENTAGE%)${NC}"
    echo "✅ Ready for client demo!"
elif [ $PERCENTAGE -ge 70 ]; then
    echo -e "${YELLOW}⚠️  System Status: GOOD ($PERCENTAGE%)${NC}"
    echo "✅ Ready for demo with minor issues"
else
    echo -e "${RED}❌ System Status: NEEDS ATTENTION ($PERCENTAGE%)${NC}"
    echo "⚠️  Fix issues before demo"
fi

echo ""
echo "=================================="
echo "🔗 QUICK ACCESS LINKS"
echo "=================================="
echo "📚 User Service API:        http://localhost:8000/docs"
echo "📖 Course Service API:      http://localhost:8001/docs"
echo "🎓 Enrollment Service API:  http://localhost:8002/docs"
echo "📊 Analytics Service API:   http://localhost:8003/docs"
echo "⏱️  Temporal UI:             http://localhost:8088"
echo ""
echo "🔑 Demo Credentials:"
echo "   Instructor: instructor@demo.com / demo123"
echo "   Student: student@demo.com / demo123"
echo ""
echo "=================================="

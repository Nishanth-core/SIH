# VoiceBench — Complete Frontend Development Specification

Build a **modern, premium, responsive frontend for an AI-powered adaptive voice interview and career-learning platform called “VoiceBench.”**

The frontend must feel like a polished **AI EdTech + Career Development product**, not a basic CRUD dashboard.

The existing backend is a **FastAPI-based Voice AI interview system** using:

* FastAPI
* WebSockets
* Deepgram Speech-to-Text
* Groq Llama 3.3 70B
* Microsoft Edge TTS
* PostgreSQL
* JWT authentication

The frontend should be designed so that these backend capabilities can be connected later through APIs/WebSockets.

The most important product idea is:

> **VoiceBench assesses users through real-time adaptive voice interviews, identifies their strengths and knowledge gaps, tracks their learning progress, recommends what they should learn next, and guides them through a career roadmap.**

---

# 1. Overall Application Structure

Create a single-page application with the following primary navigation:

1. Dashboard
2. AI Interview
3. Learning
4. Progress
5. Interview History
6. Settings

Use a persistent left sidebar on desktop.

On mobile/tablet, convert the sidebar into a responsive navigation menu.

The application should have:

* VoiceBench logo at the top-left
* User profile at the bottom of the sidebar
* Active navigation state
* Smooth page transitions
* Responsive layouts
* Modern cards
* Clean typography
* Subtle animations
* Accessible controls
* Consistent spacing
* Consistent design language throughout the application

Do not make every page look identical. Each module should have its own purpose and visual hierarchy.

---

# 2. Visual Design

Use a sophisticated modern AI/EdTech design.

Preferred visual style:

* Dark navy/charcoal primary background OR elegant light dashboard with dark text
* White/neutral cards
* One primary accent color
* Very subtle gradients
* Rounded corners
* Thin borders
* Soft shadows
* Clean typography
* Minimal but meaningful animations
* Professional charts
* AI-inspired visual elements

Avoid:

* Excessive neon colors
* Gaming-style interfaces
* Excessive glowing effects
* Too many gradients
* Cluttered dashboards
* Tiny unreadable text
* Excessive icons
* Generic Bootstrap-style layouts

The product should look like something that could realistically be presented to **Smart India Hackathon judges**.

---

# 3. User Profile / Onboarding

After registration/login, allow the user to configure their learning profile.

Ask:

### What is your career goal?

Options:

* Data Scientist
* Data Analyst
* Machine Learning Engineer
* AI Engineer
* Data Engineer
* Software Developer
* Custom Career Goal

Also allow the user to select:

* Current skill level
* Areas of interest
* Preferred learning topics
* Daily learning target

Example:

**Career Goal**
Data Scientist

**Current Level**
Intermediate

**Daily Goal**
45 minutes

The selected career goal must influence the roadmap and course recommendations.

---

# 4. Dashboard

The dashboard is the most important overview page.

At the top:

## Welcome back, [User Name] 👋

Subtitle:

> Continue building your skills and prepare for your next interview.

Include a prominent:

### Start AI Interview

button.

---

# 5. Dashboard — Performance Summary

Immediately below the welcome section, display metric cards.

Example:

### Interviews

12

### Average Score

78%

### Current Level

Intermediate

### Learning Streak

5 Days

Cards must be visually prominent.

---

# 6. Dashboard — Learning Consistency

Create a section:

## Learning Consistency

Display a line graph representing learning activity over time.

The graph should reflect:

* Time spent learning
* Number of sessions
* Interview activity
* Completed learning tasks

Example:

Monday — 20 min
Tuesday — 45 min
Wednesday — 10 min
Thursday — 60 min
Friday — 50 min

Include:

### 5 Day Learning Streak 🔥

The graph should visually communicate whether the user's learning activity is increasing or decreasing.

---

# 7. Dashboard — Current Courses

Create:

## Continue Learning

Display courses currently in progress.

Each course card should show:

* Course title
* Category
* Progress percentage
* Progress bar
* Current module
* Last activity
* Continue button

Example:

### Python for Data Science

82% Complete

████████░░

Current Module:
Pandas & Data Analysis

**Continue Learning →**

Include multiple course cards when appropriate.

---

# 8. Dashboard — Today's Tasks

Create a right-side section:

## Today's Tasks

Display actionable tasks.

Example:

☐ Complete Python module

☐ Take Machine Learning interview

☐ Review weak concepts

☐ Practice SQL questions

Display:

### 2 / 4 completed

Allow tasks to be checked interactively.

---

# 9. Dashboard — Career Roadmap

This must be one of the most visible and impressive sections.

Title:

# Your Career Roadmap

Show:

### Goal: Data Scientist

### Overall Roadmap Progress: 46%

Create a visual roadmap.

Example:

Python
↓
SQL
↓
Statistics
↓
Machine Learning
↓
Deep Learning
↓
NLP / GenAI
↓
MLOps
↓
Data Scientist

Each roadmap stage should have:

* Skill/course name
* Status
* Progress percentage
* Completion state

Statuses:

✓ Completed

● In Progress

★ Recommended Next

○ Upcoming

The current stage must be visually highlighted.

Example:

Python
✓ Completed

SQL
✓ Completed

Statistics
● 72% In Progress

Machine Learning
★ Recommended Next

Deep Learning
○ Upcoming

---

# 10. Career Roadmaps

Support different career paths.

### Data Scientist Roadmap

Python
→ SQL
→ Statistics
→ Machine Learning
→ Deep Learning
→ NLP / GenAI
→ MLOps

### Data Analyst Roadmap

Excel
→ SQL
→ Statistics
→ Python
→ Data Visualization
→ Power BI/Tableau
→ Advanced Analytics

### ML Engineer Roadmap

Python
→ Mathematics/Statistics
→ Machine Learning
→ Deep Learning
→ Model Deployment
→ MLOps
→ Cloud

### AI Engineer Roadmap

Python
→ Machine Learning
→ Deep Learning
→ NLP
→ Generative AI
→ LLMs
→ RAG
→ AI Deployment

The roadmap should dynamically change based on the user's selected career goal.

---

# 11. AI Course Recommendation

This is a major feature.

The system should recommend the user's next course based on:

* Current course progress
* Completed courses
* Interview scores
* Knowledge gaps
* Learning tags
* Career goal
* Prerequisites
* Current skill level

Create a highly visible section:

# ✨ Recommended For You

Example:

### Machine Learning Fundamentals

Recommended because:

* Python completed
* SQL completed
* Statistics 85%
* ML interview score indicates improvement needed

Display:

**Why this course?**

> Your Python and statistics foundations are strong, while recent interviews indicate that Machine Learning concepts need further development.

Buttons:

**Start Course**

**View Course**

---

# 12. Course Completion Recommendation

When a course reaches:

### 100% Complete 🎉

automatically display:

# What's Next?

Example:

### You completed Python for Data Science!

Recommended Next:

## Machine Learning Fundamentals

Reason:

> You have completed the prerequisites required for Machine Learning.

Button:

### Start Recommended Course →

Also provide:

### Explore Alternatives

* Statistics
* Advanced SQL
* Data Visualization

Do not force the user into one path.

---

# 13. AI Interview Module

This is the core VoiceBench feature.

When the user clicks:

### AI Interview

show an interview setup screen.

Fields:

### Choose Topic

Examples:

* Python
* Machine Learning
* Data Structures
* DBMS
* SQL
* Java
* Aptitude
* AI / GenAI
* Custom Topic

### Difficulty

* Adaptive ⭐
* Beginner
* Intermediate
* Advanced

Adaptive should be the default.

### Interview Type

* Technical Interview
* Conceptual Assessment
* Practical Interview
* Career Preparation

### Duration

* 5 minutes
* 10 minutes
* 15 minutes
* Custom

Primary button:

# Start Interview

---

# 14. Live AI Interview Screen

This screen should feel immersive.

At the top:

### AI Technical Interview

Below that, display a small interactive AI avatar / AI visualizer.

The avatar should visually react to:

* AI speaking
* Listening
* Processing
* Waiting

Example states:

### 🔊 AI is speaking...

### 🎙 Listening...

### 🧠 Analyzing your answer...

### ✨ Preparing your next question...

Do not use a static image only. Create a subtle animated AI orb/avatar/waveform.

---

# 15. Interview Question

Display the current question prominently.

Example:

> Explain the difference between supervised and unsupervised learning and give one practical example of each.

Display:

### Question 4 of 10

### Difficulty: Intermediate

Also show a subtle adaptive indicator:

### Adaptive Level

Intermediate → Advanced ↑

Text:

> Difficulty increased based on your performance.

This makes the adaptive AI feature clearly visible.

---

# 16. Voice Interaction

The frontend must be designed for WebSocket-based voice communication.

The interface should support:

* Microphone interaction
* Audio streaming
* AI voice playback
* Listening indicator
* Speaking indicator
* Processing state
* Connection status
* Silence recovery state

Important states:

### AI SPEAKING

Disable microphone input while AI is speaking if required by backend behavior.

### LISTENING

Show animated microphone/waveform.

### PROCESSING

Show:

> Analyzing your response...

### NEXT QUESTION

Display the newly generated question and play its audio.

---

# 17. Interview Progress

During the interview display:

Question 4 / 10

Progress bar:

██████░░░░

Also display:

* Current difficulty
* Topic
* Interview duration
* Connection status

Do not overwhelm the user with too much information.

---

# 18. Adaptive Difficulty Visualization

Make adaptive questioning one of the signature features.

Display a small progression indicator:

Beginner
↓
Intermediate
↓
Advanced

As the user performs better:

8–10 → Increase difficulty

5–7 → Maintain difficulty

0–4 → Reduce difficulty

The UI should visually reflect this change.

---

# 19. Manual Difficulty Adjustment

Allow the user to request:

### Make it harder

### Make it easier

### Keep current difficulty

The interface can use small controls for this.

These should map to the backend's adaptive difficulty functionality.

---

# 20. Interview Completion

After the user finishes:

Show:

# Interview Complete 🎉

Large score:

## 8.4 / 10

Then:

### Overall Level

Advanced

### Questions Answered

10

### Strong Answers

7

### Areas to Improve

3

---

# 21. Interview Performance Report

Create a beautiful report page.

Sections:

## Overall Performance

Score
8.4 / 10

Level
Advanced

---

## Question Performance

Display every question:

Q1 — 8/10
Q2 — 9/10
Q3 — 6/10
Q4 — 10/10

Show difficulty for each question.

---

# 22. Strengths

Create:

## Your Strengths

Examples:

* Strong conceptual understanding
* Practical problem solving
* Clear technical reasoning
* Good implementation knowledge

Use attractive but subtle visual indicators.

---

# 23. Knowledge Gaps

Create:

## Areas to Improve

Examples:

* Feature Engineering
* Model Evaluation
* Ensemble Methods

These should come from the AI evaluation.

---

# 24. AI Suggestions

Create:

## AI Recommendations

The AI should provide specific actionable recommendations.

Example:

> Practice explaining model evaluation metrics and understand when accuracy, precision, recall and F1-score should be preferred.

Avoid generic statements like:

> "Practice more."

---

# 25. Learning Tags

Display AI-generated learning tags as chips.

Example:

Machine Learning

Model Evaluation

Feature Engineering

Cross Validation

---

# 26. Progress Page

Create a detailed analytics page.

Title:

# Your Progress

Show:

* Overall score
* Current skill level
* Total interviews
* Learning hours
* Current streak

Then display:

### Topic Performance

Python — 88%

SQL — 81%

Machine Learning — 72%

Statistics — 65%

Data Structures — 76%

Use clear progress indicators.

---

# 27. Skill Growth

Display:

## Skill Growth

Show how the user's performance changes over time.

Example:

Python
65% → 72% → 81% → 88%

Machine Learning
40% → 52% → 64% → 72%

The user should be able to visually see improvement.

---

# 28. Learning Progress

Display:

### Courses Completed

6

### Courses In Progress

3

### Recommended

1

### Learning Hours

42h

---

# 29. Interview History

Create:

# Interview History

Display previous sessions.

Example:

Machine Learning
8.4/10
Advanced
Today

Python
7.8/10
Intermediate
Yesterday

DBMS
6.9/10
Intermediate
Aug 16

Each entry should be clickable.

Clicking it opens the complete interview report.

Allow filtering by:

* Topic
* Score
* Difficulty
* Date

---

# 30. Learning Page

Create:

# My Learning

Sections:

### Continue Learning

Courses currently in progress.

### Recommended

AI-recommended courses.

### Explore Courses

Categories:

* Programming
* Data Science
* AI / ML
* Data Analytics
* Databases
* Cloud
* Interview Preparation

Each course card should show:

* Course title
* Difficulty
* Progress
* Duration
* Skill category
* Prerequisites
* Start/Continue button

---

# 31. Course Details Page

When a course is opened:

Show:

Course title

Description

Difficulty

Estimated duration

Skills you'll learn

Prerequisites

Modules

Progress

Example:

### Machine Learning Fundamentals

Progress: 42%

Modules:

✓ Python Refresher

✓ NumPy & Pandas

● Regression

○ Classification

○ Clustering

○ Model Evaluation

○ Feature Engineering

---

# 32. Settings

Create a clean settings page.

Sections:

### Profile

Name

Email

Career Goal

Skill Level

### Preferences

Daily Learning Goal

Preferred Topics

Interview Difficulty

### Account

Change Password

Logout

### Appearance

Light/Dark mode

---

# 33. Notifications

Include a notification icon in the top navigation.

Possible notifications:

* Course completed
* New course recommendation
* Learning streak
* Interview report ready
* Roadmap milestone reached

---

# 34. AI Mentor / Recommendation Area

Include a small AI mentor element throughout the application.

Example:

### 🤖 VoiceBench AI

> Your Machine Learning score improved by 12% this month.

Or:

> You've completed the prerequisites for Deep Learning. Would you like to start it?

The AI mentor should feel helpful but not intrusive.

---

# 35. Dashboard Information Hierarchy

The dashboard should prioritize:

1. Welcome / Start Interview
2. Performance summary
3. Learning consistency
4. Current courses
5. Today's tasks
6. Career roadmap
7. AI recommendation
8. Recent interviews

The user should understand their current status within a few seconds.

---

# 36. Backend Integration Preparation

Do not hardcode the final architecture.

Create clean frontend service/API layers so the existing backend can be connected.

Prepare frontend functions/services for:

### Authentication

POST `/auth/register`

POST `/auth/login`

### Interview

POST `/interview/start`

WebSocket:

`/ws/interview/{id}`

### Interview Results

POST `/interview/end/interview/{id}`

### History

GET `/history`

### Reports

GET `/report/{id}`

The actual API URLs should be stored in environment variables.

Do not expose API keys in frontend code.

---

# 37. WebSocket Architecture

The live interview interface should be designed to support:

Frontend microphone
↓
WebSocket
↓
Backend
↓
Deepgram STT
↓
Groq AI
↓
Edge TTS
↓
Frontend audio playback

The UI must clearly represent the state of this process.

---

# 38. Demo Mode

Because this is an SIH prototype, create a frontend demo mode with realistic sample data.

The application should still look complete even when backend APIs are not connected.

Demo data should include:

* Sample user
* Sample interviews
* Sample scores
* Sample courses
* Sample roadmap
* Sample recommendations
* Sample progress

Make it easy to replace demo data with real API responses later.

---

# 39. Important UX Requirement

Every major feature must be **visible and understandable without opening multiple menus**.

The judges should immediately see:

### Adaptive AI Interview

### Voice Interaction

### Personalized Evaluation

### Learning Progress

### Career Roadmap

### AI Course Recommendation

These are the core differentiators.

---

# 40. Core Product Loop

Design the application around this continuous loop:

USER SELECTS CAREER GOAL

↓

CAREER ROADMAP CREATED

↓

USER STARTS LEARNING

↓

COURSE PROGRESS TRACKED

↓

AI INTERVIEW ASSESSES USER

↓

AI IDENTIFIES STRENGTHS / WEAKNESSES

↓

ROADMAP PROGRESS UPDATED

↓

AI RECOMMENDS NEXT COURSE

↓

USER LEARNS

↓

USER TAKES ANOTHER INTERVIEW

↓

PERFORMANCE IMPROVES

↓

NEXT RECOMMENDATION

This loop should be reflected in the UI.

---

# 41. Signature Feature

The most important concept to communicate visually is:

## Assess → Analyze → Recommend → Learn → Reassess

Create a small visual representation of this concept on the dashboard or landing page.

---

# 42. Responsive Design

The application must work properly on:

* Desktop
* Laptop
* Tablet
* Mobile

Desktop:

Persistent sidebar + main content.

Tablet:

Collapsible sidebar.

Mobile:

Bottom navigation or hamburger navigation.

Cards should stack vertically on small screens.

Charts should resize responsively.

No horizontal overflow.

---

# 43. Accessibility

Use:

* Semantic HTML
* Accessible buttons
* Proper labels
* Keyboard navigation
* Visible focus states
* Good contrast
* ARIA labels where appropriate

Do not rely on color alone to communicate status.

---

# 44. Animation

Use subtle animations for:

* Page transitions
* Progress bars
* AI avatar
* Voice waveform
* Course completion
* Roadmap progression
* Recommendation appearance

Do not over-animate the dashboard.

The live interview can have more animation than other pages.

---

# 45. Code Quality

Use a clean component-based architecture.

Suggested structure:

src/
├── components/
│   ├── Sidebar
│   ├── Topbar
│   ├── MetricCard
│   ├── ProgressBar
│   ├── CourseCard
│   ├── Roadmap
│   ├── AIAvatar
│   ├── VoiceVisualizer
│   ├── InterviewQuestion
│   ├── InterviewReport
│   └── RecommendationCard
│
├── pages/
│   ├── Dashboard
│   ├── Interview
│   ├── Learning
│   ├── Progress
│   ├── History
│   └── Settings
│
├── services/
│   ├── auth
│   ├── interview
│   ├── history
│   ├── courses
│   └── recommendations
│
├── hooks/
├── context/
├── utils/
├── assets/
└── App

Keep components reusable.

---

# 46. Final Design Goal

The final application should look like a combination of:

**AI Interviewer + Learning Management System + Career Roadmap + Personal AI Mentor + Performance Analytics**

but it must feel like **one unified product**.

The application should communicate this message immediately:

> **VoiceBench doesn't just test what you know. It understands where you are, identifies what you need, and guides you toward where you want to go.**

Build the frontend as a polished, hackathon-ready prototype with realistic demo data, complete navigation, responsive layouts, interactive states, and clean architecture ready for backend integration.

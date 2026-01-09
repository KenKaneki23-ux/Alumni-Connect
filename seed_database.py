from app import create_app
from app.models import Student, Alumni, Admin, Job, Event, MentorshipRequest
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    print("🌱 Seeding database...")
    
    print("Clearing existing data...")
    try:
        MentorshipRequest.drop_collection()
        Job.drop_collection()
        Event.drop_collection()
        Student.drop_collection()
        Alumni.drop_collection()
        Admin.drop_collection()
        print("✓ Collections dropped successfully")
    except:
        print("! Some collections don't exist yet (first run)")
    
    print("Creating admin user...")
    admin = Admin(
        email="admin@alumniconnect.com",
        full_name="System Administrator"
    )
    admin.set_password("admin123")
    admin.save()
    print(f"✓ Created admin: {admin.email}")
    
    print("\nCreating students...")
    students = []
    
    student1 = Student(
        email="bharat@student.com",
        full_name="Bharat Singh",
        enrollment_number="2021CS001",
        academic_year="2024",
        department="Computer Science",
        profile_strength=80,
        bio="Passionate about AI and Machine Learning"
    )
    student1.set_password("student123")
    student1.save()
    students.append(student1)
    print(f"✓ Created student: {student1.full_name}")
    
    student2 = Student(
        email="priya@student.com",
        full_name="Priya Sharma",
        enrollment_number="2021CS002",
        academic_year="2024",
        department="Computer Science",
        profile_strength=65,
        bio="Frontend developer interested in UI/UX"
    )
    student2.set_password("student123")
    student2.save()
    students.append(student2)
    print(f"✓ Created student: {student2.full_name}")
    
    student3 = Student(
        email="rahul@student.com",
        full_name="Rahul Jones",
        enrollment_number="2022DS001",
        academic_year="2025",
        department="Data Science",
        profile_strength=70
    )
    student3.set_password("student123")
    student3.save()
    students.append(student3)
    print(f"✓ Created student: {student3.full_name}")
    
    print("\nCreating alumni...")
    alumni_list = []
    
    alumni1 = Alumni(
        email="shrikant@alumni.com",
        full_name="Shrikant Tiwari",
        graduation_year="2018",
        department="Computer Science",
        company="Google",
        position="Senior Software Engineer",
        linkedin="linkedin.com/in/shrikant",
        bio="10+ years in software development. Love mentoring students!",
        is_verified=True,
        verified_at=datetime.utcnow(),
        verified_by=admin
    )
    alumni1.set_password("alumni123")
    alumni1.save()
    alumni_list.append(alumni1)
    print(f"✓ Created verified alumni: {alumni1.full_name}")
    
    alumni2 = Alumni(
        email="jessica@alumni.com",
        full_name="Jessica Smith",
        graduation_year="2019",
        department="Computer Science",
        company="TechGlobal",
        position="Product Manager",
        bio="Helping students navigate their career paths",
        is_verified=True,
        verified_at=datetime.utcnow(),
        verified_by=admin
    )
    alumni2.set_password("alumni123")
    alumni2.save()
    alumni_list.append(alumni2)
    print(f"✓ Created verified alumni: {alumni2.full_name}")
    
    alumni3 = Alumni(
        email="david@alumni.com",
        full_name="David Kim",
        graduation_year="2017",
        department="Electrical Engineering",
        company="Microsoft",
        position="Software Engineer",
        is_verified=True,
        verified_at=datetime.utcnow(),
        verified_by=admin
    )
    alumni3.set_password("alumni123")
    alumni3.save()
    alumni_list.append(alumni3)
    print(f"✓ Created verified alumni: {alumni3.full_name}")
    
    alumni4 = Alumni(
        email="palak@alumni.com",
        full_name="Palak Nahariya",
        graduation_year="2020",
        department="Electrical Engineering",
        company="StartupXYZ",
        position="Founder",
        is_verified=False
    )
    alumni4.set_password("alumni123")
    alumni4.save()
    alumni_list.append(alumni4)
    print(f"✓ Created unverified alumni: {alumni4.full_name}")
    
    print("\nCreating job postings...")
    
    job1 = Job(
        title="Software Engineering Intern",
        company="Google",
        description="We're looking for talented interns to join our engineering team. Work on cutting-edge projects with experienced mentors.",
        requirements="Python, Data Structures, Algorithms",
        job_type="internship",
        location="Bangalore, India",
        is_remote=False,
        salary_range="₹50,000 - ₹75,000/month",
        posted_by=alumni1,
        is_active=True
    )
    job1.save()
    print(f"✓ Created job: {job1.title}")
    
    job2 = Job(
        title="Frontend Developer",
        company="TechGlobal",
        description="Join our team to build beautiful, responsive web applications using React and modern CSS frameworks.",
        requirements="React, JavaScript, CSS, HTML",
        job_type="full-time",
        location="Remote",
        is_remote=True,
        salary_range="₹8-12 LPA",
        posted_by=alumni2,
        is_active=True
    )
    job2.save()
    print(f"✓ Created job: {job2.title}")
    
    job3 = Job(
        title="UI/UX Designer Intern",
        company="Microsoft",
        description="Design intuitive user experiences for our products. Learn from industry experts.",
        requirements="Figma, Adobe XD, User Research",
        job_type="internship",
        location="Hyderabad, India",
        is_remote=False,
        posted_by=alumni3,
        is_active=True
    )
    job3.save()
    print(f"✓ Created job: {job3.title}")
    
    print("\nCreating events...")
    
    event1 = Event(
        title="Future of AI in Tech",
        description="Join us for an insightful discussion on how AI is shaping the future of technology.",
        event_type="webinar",
        date=datetime.utcnow() + timedelta(days=15),
        location="Online",
        is_online=True,
        meeting_link="https://meet.google.com/xyz-abc-def",
        max_attendees=100,
        host=alumni1
    )
    event1.save()
    print(f"✓ Created event: {event1.title}")
    
    event2 = Event(
        title="Resume Workshop",
        description="Learn how to craft a compelling resume that gets you noticed by recruiters.",
        event_type="workshop",
        date=datetime.utcnow() + timedelta(days=36),
        location="Online",
        is_online=True,
        meeting_link="https://zoom.us/j/123456",
        host=alumni2
    )
    event2.save()
    print(f"✓ Created event: {event2.title}")
    
    event3 = Event(
        title="Alumni Networking Mixer",
        description="Network with alumni from various batches and industries. Great opportunity for career guidance!",
        event_type="networking",
        date=datetime.utcnow() + timedelta(days=45),
        location="University Campus, Main Hall",
        is_online=False,
        host=admin
    )
    event3.save()
    print(f"✓ Created event: {event3.title}")
    
    print("\nCreating mentorship requests...")
    
    student1.connected_mentors = [alumni1, alumni2]
    student1.save()
    
    request1 = MentorshipRequest(
        student=student3,
        mentor=alumni1,
        message="Hi! I admire your work in AI. Can you guide me on my final year project?",
        status="pending"
    )
    request1.save()
    print(f"✓ Created mentorship request: {student3.full_name} → {alumni1.full_name}")
    
    request2 = MentorshipRequest(
        student=student2,
        mentor=alumni2,
        message="Looking for advice on internship interviews at your company.",
        status="pending"
    )
    request2.save()
    print(f"✓ Created mentorship request: {student2.full_name} → {alumni2.full_name}")
    
    job1.applicants = [student1, student2]
    job1.save()
    
    job2.applicants = [student1]
    job2.save()
    
    job3.applicants = [student2, student3]
    job3.save()
    
    event1.attendees = [student1, student2]
    event1.save()
    
    event2.attendees = [student1]
    event2.save()
    
    print("\n" + "="*50)
    print("✅ Database seeded successfully!")
    print("="*50)
    print("\n📊 Summary:")
    print(f"  • Admin: 1")
    print(f"  • Students: {len(students)}")
    print(f"  • Alumni: {len(alumni_list)} (3 verified, 1 pending)")
    print(f"  • Jobs: 3")
    print(f"  • Events: 3")
    print(f"  • Mentorship Requests: 2")
    print("\n🔐 Test Credentials:")
    print("  Admin:")
    print("    Email: admin@alumniconnect.com")
    print("    Password: admin123")
    print("\n  Student:")
    print("    Email: bharat@student.com")
    print("    Password: student123")
    print("\n  Alumni:")
    print("    Email: shrikant@alumni.com")
    print("    Password: alumni123")
    print("\n🚀 You can now login and test the application!")

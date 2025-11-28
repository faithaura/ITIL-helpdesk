from app import create_app, db, bcrypt
from app.models import User, Incident

# Create the app context
app = create_app()

with app.app_context():
    print("⚙️ Resetting database...")

    
    # 2️⃣ Recreate tables
    db.create_all()
    print("✅ Recreated all tables successfully.")

    # 3️⃣ Create Admin User
    admin = User(
        username="admin",
        email="admin@helpdesk.com",
        role="admin"
    )
    admin.set_password("Admin123!")

    # 4️⃣ Create Staff Users
    staff1 = User(
        username="ict_staff",
        email="ict_staff@helpdesk.com",
        role="staff",
        department="ICT Staff"
    )
    staff1.set_password("ict123")

    staff2 = User(
        username="network_staff",
        email="network_staff@helpdesk.com",
        role="staff",
        department="Network Staff"
    )
    staff2.set_password("network123")

    staff3 = User(
        username="software_staff",
        email="software_staff@helpdesk.com",
        role="staff",
        department="Software Staff"
    )
    staff3.set_password("software123")

    staff4 = User(
        username="hardware_staff",
        email="hardware_staff@helpdesk.com",
        role="staff",
        department="Hardware Staff"
    )
    staff4.set_password("hardware123")

    # 5️⃣ Add everything to DB
    db.session.add_all([admin, staff1, staff2, staff3, staff4])
    db.session.commit()

    print("🎉 Database reset complete!")
    print("✅ Admin user created: admin@example.com / admin123")
    print("✅ Staff users created (password: password123):")
    print("   - ict_staff@helpdesk.com (ICT Staff)")
    print("   - network_staff@helpdesk.com (Network Staff)")
    print("   - software_staff@helpdesk.com (Software Staff)")
    print("   - hardware_staff@helpdesk.com (Hardware Staff)")

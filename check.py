from database import client, save_session, sessions_collection

print("Connected to:", client.address)
print("Before:", sessions_collection.count_documents({}))

save_session("TEST", "Beginner", [{"question": "test"}])

print("After:", sessions_collection.count_documents({}))
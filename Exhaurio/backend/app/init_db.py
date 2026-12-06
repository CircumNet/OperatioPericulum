from .database import Base,engine
from . import models
if __name__=="__main__":
    Base.metadata.create_all(bind=engine)
    print("Development database tables created.")

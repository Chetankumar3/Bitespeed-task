from fastapi import FastAPI, Depends
from typing import Union
from sqlalchemy import select, update, or_, and_, exists
from sqlalchemy.orm import Session

import DB_models
import models
from database import engine, get_db

DB_models.Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post(
    "/identify",
    response_model=Union[dict[str, models.UserResponse], models.api_response],
)
def identify(user: models.User, db: Session = Depends(get_db)):
    try:
        DBref = DB_models.contact

        row = (
            db.execute(
                select(DBref).where(
                    and_(
                        DBref.email == user.email, DBref.phoneNumber == user.phoneNumber
                    )
                )
            )
            .scalars()
            .first()
        )

        primaryId = 0
        if not row:
            alreadyExists = db.execute(
                select(
                    and_(
                        exists().where(DBref.email==user.email),
                        exists().where(DBref.phoneNumber==user.phoneNumber),
                    )
                )
            ).scalars().first()

            newContactId = -1
            if not alreadyExists:
                newContact = DB_models.contact(**user.model_dump(exclude_unset=True))
                db.add(newContact)
                db.flush()

                db.execute(
                    update(DBref)
                    .where(DBref.id == newContact.id)
                    .values(linkedId=newContact.id)
                )

                newContactId = newContact.id

            conditions = []
            if user.email:
                conditions.append(DBref.email == user.email)
            if user.phoneNumber:
                conditions.append(DBref.phoneNumber == user.phoneNumber)

            primaryIds = (
                db.execute(select(DBref.linkedId).where(or_(*conditions)))
                .scalars()
                .all()
            )

            primaryId = (
                db.execute(
                    select(DBref.id)
                    .where(DBref.id.in_(primaryIds))
                    .order_by(DBref.createdAt.asc())
                    .limit(1)
                )
                .scalars()
                .first()
            )

            db.execute(
                update(DBref)
                .where(or_(DBref.linkedId.in_(primaryIds), DBref.id == newContactId))
                .values(linkedId=primaryId, linkPrecedence="secondary")
            )
            db.execute(
                update(DBref)
                .where(DBref.id == primaryId)
                .values(linkPrecedence="primary")
            )

            db.commit()
        else:
            primaryId = row.linkedId if row.linkedId else row.id

        emails_query = db.execute(
            select(DBref.email)
            .distinct()
            .where(
                and_(
                    DBref.email.isnot(None), 
                    or_(DBref.id == primaryId, DBref.linkedId == primaryId)
                )
            )
        ).scalars().all()

        phone_query = db.execute(
            select(DBref.phoneNumber)
            .distinct()
            .where(
                and_(
                    DBref.phoneNumber.isnot(None),
                    or_(DBref.id == primaryId, DBref.linkedId == primaryId)
                )
            )
        ).scalars().all()

        secondary_ids = db.execute(
            select(DBref.id)
            .where(and_(DBref.id != primaryId, DBref.linkedId == primaryId))
        ).scalars().all()

        result = models.UserResponse(
            primaryContactId=primaryId,
            emails=list(emails_query),
            phoneNumbers=list(phone_query),
            secondaryContactIds=list(secondary_ids)
        )

        return {"contact": result}
    except Exception as e:
        db.rollback()  # Revert all changes
        return models.api_response(
            success=False, message=f"Failed to process: {str(e)}"
        )

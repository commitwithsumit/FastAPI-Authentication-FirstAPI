from typing import List
from fastapi import APIRouter, Depends, status, HTTPException
from blog import models, schemas, database, oauth2
from sqlalchemy.orm import session

router = APIRouter(
    prefix="/blog",
    tags=['Blogs']
)
get_db= database.get_db

@router.get('/',response_model= List[schemas.showBlogs])
def all(db: session= Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    blogs=db.query(models.Blog).all()
    return blogs

@router.post('/',response_model=schemas.showBlogs, status_code=status.HTTP_201_CREATED)
def create(request: schemas.Blog, db: session= Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    new_blog = models.Blog(title=request.title, body=request.body, user_id=current_user.id)
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog

@router.delete('/{id}',status_code=status.HTTP_204_NO_CONTENT)
def destroy(id, db:session= Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    db.query(models.Blog).filter(models.Blog.id==id).delete(synchronize_session=False)
    db.commit()
    return 'done'

@router.put('/{id}',status_code=status.HTTP_202_ACCEPTED)
def update(id,request: schemas.Blog, db:session= Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    db.query(models.Blog).filter(models.Blog.id==id).update({'title': request.title, 'body': request.body})
    db.commit()
    return 'updated'

@router.get('/{id}', status_code=200,response_model=schemas.showBlogs)
def show(id,db: session= Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    blog=db.query(models.Blog).filter(models.Blog.id==id).first()
    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Blog with id {id} is not available")
    return blog

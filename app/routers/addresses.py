import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/addresses",
    tags=["addresses"],
)


@router.post(
    "/",
    response_model=schemas.AddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new address",
)
def create_address(
    address: schemas.AddressCreate,
    db: Session = Depends(get_db),
) -> schemas.AddressResponse:
    """Create and persist a new address entry."""
    logger.info(f"POST /addresses — creating: {address.street}, {address.city}")
    return crud.create_address(db=db, address=address)


@router.get(
    "/nearby",
    response_model=List[schemas.AddressResponse],
    summary="Find addresses within a distance",
)
def get_nearby_addresses(
    latitude: float = Query(..., ge=-90.0, le=90.0, description="Search origin latitude"),
    longitude: float = Query(..., ge=-180.0, le=180.0, description="Search origin longitude"),
    distance_km: float = Query(..., gt=0, description="Search radius in kilometres"),
    db: Session = Depends(get_db),
) -> List[schemas.AddressResponse]:
    """
    Retrieve all addresses within `distance_km` kilometres of the given coordinates.

    Uses geodesic distance (accounts for Earth's curvature) for accuracy.
    """
    logger.info(
        f"GET /addresses/nearby — lat={latitude}, lon={longitude}, radius={distance_km}km"
    )
    return crud.get_addresses_within_distance(db, latitude, longitude, distance_km)


@router.get(
    "/",
    response_model=List[schemas.AddressResponse],
    summary="List all addresses",
)
def list_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
) -> List[schemas.AddressResponse]:
    """Return a paginated list of all stored addresses."""
    logger.info(f"GET /addresses — skip={skip}, limit={limit}")
    return crud.get_addresses(db, skip=skip, limit=limit)


@router.get(
    "/{address_id}",
    response_model=schemas.AddressResponse,
    summary="Get an address by ID",
)
def get_address(
    address_id: int,
    db: Session = Depends(get_db),
) -> schemas.AddressResponse:
    """Fetch a single address by its ID."""
    logger.info(f"GET /addresses/{address_id}")
    address = crud.get_address(db, address_id)
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id={address_id} not found",
        )
    return address


@router.put(
    "/{address_id}",
    response_model=schemas.AddressResponse,
    summary="Update an address",
)
def update_address(
    address_id: int,
    address_update: schemas.AddressUpdate,
    db: Session = Depends(get_db),
) -> schemas.AddressResponse:
    """
    Partially update an existing address.
    Only fields included in the request body will be modified.
    """
    logger.info(f"PUT /addresses/{address_id}")
    updated = crud.update_address(db, address_id, address_update)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id={address_id} not found",
        )
    return updated


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an address",
)
def delete_address(
    address_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Permanently remove an address by its ID."""
    logger.info(f"DELETE /addresses/{address_id}")
    deleted = crud.delete_address(db, address_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id={address_id} not found",
        )

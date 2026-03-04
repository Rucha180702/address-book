import logging
from typing import List, Optional

from geopy.distance import geodesic
from sqlalchemy.orm import Session

from app import schemas
from app.models import Address

logger = logging.getLogger(__name__)


def get_address(db: Session, address_id: int) -> Optional[Address]:
    """Fetch a single address by its primary key. Returns None if not found."""
    address = db.query(Address).filter(Address.id == address_id).first()
    if address:
        logger.debug(f"Fetched address id={address_id}")
    else:
        logger.warning(f"Address id={address_id} not found")
    return address


def get_addresses(db: Session, skip: int = 0, limit: int = 100) -> List[Address]:
    """Fetch a paginated list of all addresses."""
    addresses = db.query(Address).offset(skip).limit(limit).all()
    logger.info(f"Listed {len(addresses)} addresses (skip={skip}, limit={limit})")
    return addresses


def create_address(db: Session, address: schemas.AddressCreate) -> Address:
    """Persist a new address to the database and return the created record."""
    db_address = Address(**address.model_dump())
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    logger.info(
        f"Created address id={db_address.id}: "
        f"{db_address.street}, {db_address.city}, {db_address.country}"
    )
    return db_address


def update_address(
    db: Session, address_id: int, address_update: schemas.AddressUpdate
) -> Optional[Address]:
    """
    Apply a partial update to an existing address.
    Only fields explicitly provided in the request body are modified.
    Returns None if the address does not exist.
    """
    db_address = get_address(db, address_id)
    if not db_address:
        return None

    update_data = address_update.model_dump(exclude_unset=True)
    if not update_data:
        logger.warning(f"Update request for id={address_id} contained no fields to update")
        return db_address

    for field, value in update_data.items():
        setattr(db_address, field, value)

    db.commit()
    db.refresh(db_address)
    logger.info(f"Updated address id={address_id} with fields: {list(update_data.keys())}")
    return db_address


def delete_address(db: Session, address_id: int) -> bool:
    """
    Delete an address by ID.
    Returns True if deleted successfully, False if the address was not found.
    """
    db_address = get_address(db, address_id)
    if not db_address:
        return False

    db.delete(db_address)
    db.commit()
    logger.info(f"Deleted address id={address_id}")
    return True


def get_addresses_within_distance(
    db: Session,
    latitude: float,
    longitude: float,
    distance_km: float,
) -> List[Address]:
    """
    Return all addresses within `distance_km` kilometres of the given coordinates.

    Uses the geodesic (ellipsoidal) distance model via geopy for accuracy,
    which accounts for the Earth's curvature — more reliable than the
    flat-earth Haversine formula for longer distances.
    """
    all_addresses = db.query(Address).all()
    origin = (latitude, longitude)
    nearby: List[Address] = []

    for address in all_addresses:
        point = (address.latitude, address.longitude)
        dist_km = geodesic(origin, point).km
        if dist_km <= distance_km:
            nearby.append(address)

    logger.info(
        f"Distance search: found {len(nearby)} of {len(all_addresses)} addresses "
        f"within {distance_km}km of ({latitude}, {longitude})"
    )
    return nearby

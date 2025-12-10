from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, Boolean,
    ForeignKey, Table, UniqueConstraint
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from sqlalchemy.types import JSON

Base = declarative_base()

# ---------- association tables for many-to-many seller lists ----------

ownership_sellers = Table(
    "ownership_sellers",
    Base.metadata,
    Column("ownership_id", Integer, ForeignKey("ownership_record.id", ondelete="CASCADE"), primary_key=True),
    Column("person_id", Integer, ForeignKey("person.id", ondelete="CASCADE"), primary_key=True),
)

portionowner_sellers = Table(
    "portionowner_sellers",
    Base.metadata,
    Column("portion_id", Integer, ForeignKey("portion_owner.id", ondelete="CASCADE"), primary_key=True),
    Column("person_id", Integer, ForeignKey("person.id", ondelete="CASCADE"), primary_key=True),
)

currentowner_sellers = Table(
    "currentowner_sellers",
    Base.metadata,
    Column("current_id", Integer, ForeignKey("current_owner.id", ondelete="CASCADE"), primary_key=True),
    Column("person_id", Integer, ForeignKey("person.id", ondelete="CASCADE"), primary_key=True),
)


# ---------- core lookup / people ----------

class Person(Base):
    __tablename__ = "person"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(512), nullable=False, default="")
    dob = Column(String(64), nullable=True, default="")         # store as string for now
    family_members = Column(JSON, nullable=False, default=[])    # list of strings
    address = Column(Text, nullable=True, default="")
    phone = Column(String(64), nullable=True, default="")
    email = Column(String(256), nullable=True, default="")
    pan = Column(String(32), nullable=True, default="")
    aadhaar = Column(String(64), nullable=True, default="")
    occupation = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    # backrefs
    bought_ownerships = relationship("OwnershipRecord", back_populates="buyer", foreign_keys="OwnershipRecord.buyer_id")
    sale_deeds = relationship("SaleDeed", back_populates="created_by_person")  # optional usage

    def __repr__(self):
        return f"<Person id={self.id} name={self.name!r}>"


# ---------- property master & address ----------

class PropertyMaster(Base):
    __tablename__ = "property_master"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pra = Column(String(128), nullable=True, default="")
    file_no = Column(String(128), nullable=True, default="")
    file_name = Column(String(256), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    # relationships
    address = relationship("PropertyAddress", back_populates="property", uselist=False, cascade="all, delete-orphan")
    ownership_records = relationship("OwnershipRecord", back_populates="property", cascade="all, delete-orphan")
    portion_owners = relationship("PortionOwner", back_populates="property", cascade="all, delete-orphan")
    construction_details = relationship("ConstructionDetails", back_populates="property", uselist=False, cascade="all, delete-orphan")
    share_certificates = relationship("ShareCertificate", back_populates="property", cascade="all, delete-orphan")
    club_memberships = relationship("ClubMembership", back_populates="property", cascade="all, delete-orphan")
    legal_details = relationship("LegalDetails", back_populates="property", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PropertyMaster id={self.id} pra={self.pra!r}>"


class PropertyAddress(Base):
    __tablename__ = "property_address"

    id = Column(Integer, primary_key=True, autoincrement=True)  # Address id - unique generated
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    plot_no = Column(String(128), nullable=True, default="")
    road_no = Column(String(128), nullable=True, default="")
    street_name = Column(String(256), nullable=True, default="")
    initial_plot_size = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="address")

    def __repr__(self):
        return f"<PropertyAddress id={self.id} plot={self.plot_no!r}>"


# ---------- sale deed ----------

class SaleDeed(Base):
    __tablename__ = "sale_deed"

    id = Column(Integer, primary_key=True, autoincrement=True)   # Sale deed id - unique generated
    sale_deed_no = Column(String(256), nullable=True, index=True)
    book_no = Column(String(128), nullable=True, default="")
    page_no = Column(String(128), nullable=True, default="")
    signing_date = Column(String(64), nullable=True, default="")
    registry_status = Column(String(128), nullable=True, default="")
    owners_portion_sold = Column(String(128), nullable=True, default="")
    total_property_portion_sold = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    # optional: if you want to know who created the sale deed as Person
    created_by_id = Column(Integer, ForeignKey("person.id"), nullable=True)
    created_by_person = relationship("Person", back_populates="sale_deeds", foreign_keys=[created_by_id])

    # backrefs
    ownership_records = relationship("OwnershipRecord", back_populates="sale_deed")

    __table_args__ = (
        UniqueConstraint("sale_deed_no", name="uq_sale_deed_no"),
    )

    def __repr__(self):
        return f"<SaleDeed id={self.id} deed_no={self.sale_deed_no!r}>"


# ---------- ownership / transaction ----------

class OwnershipRecord(Base):
    __tablename__ = "ownership_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_uid = Column(String(128), nullable=True, unique=True)   # Owner id - unique (optional external id)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("person.id"), nullable=True)   # link to person table if available
    sale_deed_id = Column(Integer, ForeignKey("sale_deed.id"), nullable=True)

    sale_deed = relationship("SaleDeed", back_populates="ownership_records")
    buyer = relationship("Person", back_populates="bought_ownerships", foreign_keys=[buyer_id])

    # sellers: many-to-many with Person
    sellers = relationship("Person", secondary=ownership_sellers, backref="sold_ownerships")

    transfer_type = Column(String(128), nullable=True, default="")
    buyer_portion = Column(String(128), nullable=True, default="")
    total_stamp_duty_paid = Column(String(128), nullable=True, default="")
    notes = Column(Text, nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="ownership_records")

    def __repr__(self):
        return f"<OwnershipRecord id={self.id} property_id={self.property_id} buyer_id={self.buyer_id}>"


# ---------- current owner (current owner snapshot) ----------

class CurrentOwner(Base):
    __tablename__ = "current_owner"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("person.id"), nullable=True)

    buyer = relationship("Person", foreign_keys=[buyer_id])
    sellers = relationship("Person", secondary=currentowner_sellers)
    buyer_portion = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster")  # optional backref

    def __repr__(self):
        return f"<CurrentOwner id={self.id} property_id={self.property_id} buyer_id={self.buyer_id}>"


# ---------- portion owners ----------

class PortionOwner(Base):
    __tablename__ = "portion_owner"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("person.id"), nullable=True)

    buyer = relationship("Person", foreign_keys=[buyer_id])
    sellers = relationship("Person", secondary=portionowner_sellers)
    buyer_portion = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="portion_owners")

    def __repr__(self):
        return f"<PortionOwner id={self.id} property_id={self.property_id} buyer_id={self.buyer_id}>"


# ---------- construction details ----------

class ConstructionDetails(Base):
    __tablename__ = "construction_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False, unique=True)
    coverage_built_up_area = Column(String(128), nullable=True, default="")
    circle_rate_colony = Column(String(128), nullable=True, default="")
    land_price_per_sqm = Column(String(128), nullable=True, default="")
    construction_price_per_sqm = Column(String(128), nullable=True, default="")
    total_covered_area = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="construction_details")

    def __repr__(self):
        return f"<ConstructionDetails id={self.id} property_id={self.property_id}>"


# ---------- legal / court cases ----------

class LegalDetails(Base):
    __tablename__ = "legal_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False, unique=True)
    registrar_office = Column(String(256), nullable=True, default="")
    court_cases = Column(JSON, nullable=False, default=[])  # list of case strings or dicts
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="legal_details")

    def __repr__(self):
        return f"<LegalDetails id={self.id} property_id={self.property_id}>"


# ---------- share certificate ----------

class ShareCertificate(Base):
    __tablename__ = "share_certificate"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    certificate_number = Column(String(256), nullable=True, default="")
    buyer_id = Column(Integer, ForeignKey("person.id"), nullable=True)
    date_of_transfer = Column(String(64), nullable=True, default="")
    date_of_ending = Column(String(64), nullable=True, default="")
    notes = Column(Text, nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    buyer = relationship("Person")
    property = relationship("PropertyMaster", back_populates="share_certificates")

    def __repr__(self):
        return f"<ShareCertificate id={self.id} cert_no={self.certificate_number!r}>"


# ---------- club membership ----------

class ClubMembership(Base):
    __tablename__ = "club_membership"

    id = Column(Integer, primary_key=True, autoincrement=True)
    property_id = Column(Integer, ForeignKey("property_master.id", ondelete="CASCADE"), nullable=False)
    member_name = Column(String(512), nullable=True, default="")
    allocation_date = Column(String(64), nullable=True, default="")
    membership_end_date = Column(String(64), nullable=True, default="")
    membership_number = Column(String(128), nullable=True, default="")
    source_page = Column(JSON, nullable=False, default=[])

    property = relationship("PropertyMaster", back_populates="club_memberships")

    def __repr__(self):
        return f"<ClubMembership id={self.id} member={self.member_name!r}>"

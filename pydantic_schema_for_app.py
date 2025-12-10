from typing import List
from pydantic import BaseModel, Field, ConfigDict


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PropertyAddress(ORMBase):
    plot_no: str = ""
    road_no: str = ""
    street_name: str = ""
    initial_plot_size: str = ""
    source_page: List[str] = Field(default_factory=list)


class Person(ORMBase):
    name: str = ""
    dob: str = ""
    family_members: List[str] = Field(default_factory=list)
    address: str = ""
    phone: str = ""
    email: str = ""
    pan: str = ""
    aadhaar: str = ""
    occupation: str = ""
    source_page: List[str] = Field(default_factory=list)


class SaleDeed(ORMBase):
    sale_deed_no: str = ""
    book_no: str = ""
    page_no: str = ""
    signing_date: str = ""
    registry_status: str = ""
    owners_portion_sold: str = ""
    total_property_portion_sold: str = ""
    source_page: List[str] = Field(default_factory=list)


class OwnershipRecord(ORMBase):
    buyer: Person = Field(default_factory=Person)
    sellers: List[Person] = Field(default_factory=list)
    sale_deed: SaleDeed = Field(default_factory=SaleDeed)
    transfer_type: str = ""
    buyer_portion: str = ""
    total_stamp_duty_paid: str = ""
    notes: str = ""
    source_page: List[str] = Field(default_factory=list)


class CurrentOwner(ORMBase):
    buyer: Person = Field(default_factory=Person)
    sellers: List[Person] = Field(default_factory=list)
    buyer_portion: str = ""
    source_page: List[str] = Field(default_factory=list)


class ConstructionDetails(ORMBase):
    coverage_built_up_area: str = ""
    circle_rate_colony: str = ""
    land_price_per_sqm: str = ""
    construction_price_per_sqm: str = ""
    total_covered_area: str = ""
    source_page: List[str] = Field(default_factory=list)


class ShareCertificate(ORMBase):
    certificate_number: str = ""
    buyer: Person = Field(default_factory=Person)
    date_of_transfer: str = ""
    date_of_ending: str = ""
    notes: str = ""                 # NOC / record notes
    source_page: List[str] = Field(default_factory=list)


class ClubMembership(ORMBase):
    member_name: Person = Field(default_factory=Person)
    allocation_date: str = ""
    membership_end_date: str = ""
    membership_number: str = ""
    source_page: List[str] = Field(default_factory=list)


class LegalDetails(ORMBase):
    registrar_office: str = ""
    court_cases: List[str] = Field(default_factory=list) # list of court case details, just notes
    source_page: List[str] = Field(default_factory=list)


class PropertyMaster(ORMBase):
    pra_id: str = ""
    file_no: str = ""
    file_name: str = ""
    property_address: PropertyAddress = Field(default_factory=PropertyAddress)
    ownership_records: List[OwnershipRecord] = Field(default_factory=list)
    current_owners: List[CurrentOwner] = Field(default_factory=list)
    construction_details: ConstructionDetails = Field(default_factory=ConstructionDetails)
    share_certificates: List[ShareCertificate] = Field(default_factory=list)
    club_memberships: List[ClubMembership] = Field(default_factory=list)
    legal_details: LegalDetails = Field(default_factory=LegalDetails)


class PropertyResponse(PropertyMaster):
    pass
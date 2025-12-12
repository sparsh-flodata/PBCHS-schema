# from typing import List
# from pydantic import BaseModel, Field, ConfigDict


# class ORMBase(BaseModel):
#     model_config = ConfigDict(from_attributes=True)


# class PropertyAddress(ORMBase):
#     plot_no: str = ""
#     road_no: str = ""
#     street_name: str = ""
#     initial_plot_size: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class PersonSchema(ORMBase):
#     name: str = ""
#     dob: str = ""
#     family_members: List[str] = Field(default_factory=list)
#     address: str = ""
#     phone: str = ""
#     email: str = ""
#     pan: str = ""
#     aadhaar: str = ""
#     occupation: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class SaleDeed(ORMBase):
#     sale_deed_no: str = ""
#     book_no: str = ""
#     page_no: str = ""
#     signing_date: str = ""
#     registry_status: str = ""
#     owners_portion_sold: str = ""
#     total_property_portion_sold: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class OwnershipRecord(ORMBase):
#     buyer: PersonSchema = Field(default_factory=PersonSchema)
#     sellers: List[PersonSchema] = Field(default_factory=list)
#     sale_deed: SaleDeed = Field(default_factory=SaleDeed)
#     transfer_type: str = ""
#     buyer_portion: str = ""
#     total_stamp_duty_paid: str = ""
#     notes: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class CurrentOwner(ORMBase):
#     buyer: PersonSchema = Field(default_factory=PersonSchema)
#     sellers: List[PersonSchema] = Field(default_factory=list)
#     buyer_portion: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class ConstructionDetails(ORMBase):
#     coverage_built_up_area: str = ""
#     circle_rate_colony: str = ""
#     land_price_per_sqm: str = ""
#     construction_price_per_sqm: str = ""
#     total_covered_area: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class ShareCertificate(ORMBase):
#     certificate_number: str = ""
#     buyer: PersonSchema = Field(default_factory=PersonSchema)
#     date_of_transfer: str = ""
#     date_of_ending: str = ""
#     notes: str = ""                 # NOC / record notes
#     source_page: List[str] = Field(default_factory=list)


# class ClubMembership(ORMBase):
#     member_name: PersonSchema = Field(default_factory=PersonSchema)
#     allocation_date: str = ""
#     membership_end_date: str = ""
#     membership_number: str = ""
#     source_page: List[str] = Field(default_factory=list)


# class LegalDetails(ORMBase):
#     registrar_office: str = ""
#     court_cases: List[str] = Field(default_factory=list) # list of court case details, just notes
#     source_page: List[str] = Field(default_factory=list)


# class PropertyMaster(ORMBase):
#     pra_id: str = ""
#     file_no: str = ""
#     file_name: str = ""
#     property_address: PropertyAddress = Field(default_factory=PropertyAddress)
#     ownership_records: List[OwnershipRecord] = Field(default_factory=list)
#     current_owners: List[CurrentOwner] = Field(default_factory=list)
#     construction_details: ConstructionDetails = Field(default_factory=ConstructionDetails)
#     share_certificates: List[ShareCertificate] = Field(default_factory=list)
#     club_memberships: List[ClubMembership] = Field(default_factory=list)
#     legal_details: LegalDetails = Field(default_factory=LegalDetails)


# class PropertyResponse(PropertyMaster):
#     pass





from typing import List, Union
from pydantic import BaseModel, Field, ConfigDict, model_validator


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- helpers ----
def _normalize_to_str(value: Union[str, List[str]]) -> str:
    """If a list is given, join by ', ' — otherwise return stripped string."""
    if value is None:
        return ""
    if isinstance(value, list):
        # flatten inner non-str items defensively
        return ", ".join(str(v).strip() for v in value if v is not None and str(v).strip() != "")
    return str(value).strip()


# ---- core models ----
class PropertyAddressSchema(ORMBase):
    plot_no: str = ""
    road_no: str = ""
    street_name: str = ""
    initial_plot_size: str = ""
    source_page: List[str] = Field(default_factory=list)


class PersonSchema(ORMBase):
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


class SaleDeedSchema(ORMBase):
    # you might receive lists (e.g. ["3430"]) or strings ("3430") — normalize to string
    sale_deed_no: str = ""
    book_no: str = ""
    page_no: str = ""
    signing_date: str = ""
    registry_status: str = ""
    owners_portion_sold: str = ""
    total_property_portion_sold: str = ""
    source_page: List[str] = Field(default_factory=list)

    @model_validator(mode="before")
    def _normalize_lists(cls, values):
        # normalize commonly-list fields if they're passed as lists
        for key in ("sale_deed_no", "book_no", "page_no", "signing_date",
                    "owners_portion_sold", "total_property_portion_sold"):
            if key in values:
                values[key] = _normalize_to_str(values[key])
        return values


class OwnershipRecordSchema(ORMBase):
    buyer: PersonSchema = Field(default_factory=PersonSchema)
    sellers: List[PersonSchema] = Field(default_factory=list)
    sale_deed: SaleDeedSchema = Field(default_factory=SaleDeedSchema)
    transfer_type: str = ""
    # buyer_portion in your JSON is sometimes a list -> normalize to string
    buyer_portion: str = ""
    total_stamp_duty_paid: str = ""
    notes: str = ""
    source_page: List[str] = Field(default_factory=list)

    @model_validator(mode="before")
    def _normalize_before(cls, values):
        if "buyer_portion" in values:
            values["buyer_portion"] = _normalize_to_str(values["buyer_portion"])
        return values


class CurrentOwnerSchema(ORMBase):
    buyer: PersonSchema = Field(default_factory=PersonSchema)
    sellers: List[PersonSchema] = Field(default_factory=list)
    buyer_portion: str = ""
    source_page: List[str] = Field(default_factory=list)

    @model_validator(mode="before")
    def _normalize_before(cls, values):
        if "buyer_portion" in values:
            values["buyer_portion"] = _normalize_to_str(values["buyer_portion"])
        return values


class ConstructionDetailsSchema(ORMBase):
    coverage_built_up_area: str = ""
    circle_rate_colony: str = ""
    land_price_per_sqm: str = ""
    construction_price_per_sqm: str = ""
    total_covered_area: str = ""
    source_page: List[str] = Field(default_factory=list)


class ShareCertificateSchema(ORMBase):
    certificate_number: str = ""
    # your example used buyer; previous JSON used member — both represent a PersonSchema
    member: PersonSchema = Field(default_factory=PersonSchema)
    date_of_transfer: str = ""
    date_of_ending: str = ""
    notes: str = ""  # NOC / record notes
    source_page: List[str] = Field(default_factory=list)


class ClubMembershipSchema(ORMBase):
    member: PersonSchema = Field(default_factory=PersonSchema)
    allocation_date: str = ""
    membership_end_date: str = ""
    membership_number: str = ""
    source_page: List[str] = Field(default_factory=list)


class LegalDetailsSchema(ORMBase):
    registrar_office: str = ""
    court_cases: List[str] = Field(default_factory=list)
    source_page: List[str] = Field(default_factory=list)


# ---- top-level input model ----
class PropertyDataInputSchema(ORMBase):
    pra_id: str = ""
    file_no: str = ""
    file_name: str = ""

    property_address: PropertyAddressSchema = Field(default_factory=PropertyAddressSchema)
    ownership_records: List[OwnershipRecordSchema] = Field(default_factory=list)
    current_owners: List[CurrentOwnerSchema] = Field(default_factory=list)
    construction_details: ConstructionDetailsSchema = Field(default_factory=ConstructionDetailsSchema)
    share_certificates: List[ShareCertificateSchema] = Field(default_factory=list)
    club_memberships: List[ClubMembershipSchema] = Field(default_factory=list)
    legal_details: LegalDetailsSchema = Field(default_factory=LegalDetailsSchema)


# Optional convenient response model (same shape)
class PropertyResponseSchema(PropertyDataInputSchema):
    pass

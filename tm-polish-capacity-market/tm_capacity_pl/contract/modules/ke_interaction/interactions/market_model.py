from ke_client import BindingsBase
from ke_client import ki_object
from rdflib import URIRef




@ki_object("market")
class EnergyMarketBindings(BindingsBase):
    country_uri: URIRef = URIRef("https://ubflex.bluebird.eu/country/PL")

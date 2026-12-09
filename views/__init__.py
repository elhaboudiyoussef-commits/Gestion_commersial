from views.accueil_view import AccueilView
from views.categorie_view import CategorieView
from views.produit_view import ProduitView
from views.client_view import ClientView
from views.stock_view import StockView
from views.commande_view import CommandeView
from views.facture_view import FactureView
from views.dashboard_view import DashboardView

VIEWS = {
    "Accueil": AccueilView,
    "Categories": CategorieView,
    "Produits": ProduitView,
    "Clients": ClientView,
    "Stock": StockView,
    "Commandes": CommandeView,
    "Factures": FactureView,
    "Dashboard": DashboardView,
}
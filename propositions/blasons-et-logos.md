# Blasons et logos des acteurs : ce que le droit permet

Demande de T du 20 novembre (suite 2) : de petites images pour mieux reconnaître les acteurs ; accord de T pour les
blasons et logos, « en vérifiant d'abord les droits ». Vérification faite le 20 novembre 2026 ; règles proposées par
le prototype, **à valider par T** (et à faire relire par un juriste avant toute mise en ligne publique).

## Ce qu'on a trouvé

### Les armoiries des communes

- **Aucune réglementation particulière.** Depuis la loi du 5 avril 1884, aucun texte n'encadre la façon dont une
  commune choisit ses signes distinctifs : cela relève de sa libre administration. La Commission nationale
  d'héraldique ne rend qu'un avis. Une réponse ministérielle au Sénat précise que les armoiries communales ne
  bénéficient d'aucune protection particulière (contrairement à celles des États ou des familles).
- **Une reproduction est admise**, même commerciale, tant qu'elle ne cause pas à la commune un préjudice « direct et
  certain » (Cour de cassation, 1996, citée par la Banque des Territoires). Une commune peut toutefois déposer ses
  armoiries comme marque à l'INPI.
- **Le dessin, lui, a un auteur.** Le blasonnement (la description en mots) est libre ; chaque dessin est l'œuvre de
  celui qui l'a tracé. C'est donc la licence du fichier qui s'applique, avec le nom de son auteur.

### Ce que contient Wikimedia Commons pour la Côte-d'Or

Inventaire du 20 novembre (Wikidata, propriété P94 « armoiries », puis la page de chaque fichier sur Commons) :

| | Fichiers | Licence |
|---|---|---|
| Communes | 462 fichiers pour 460 communes | 242 domaine public, 183 CC BY-SA 4.0, 41 CC BY-SA 3.0 |
| Département | 1 | CC BY-SA 3.0, mais c'est une **proposition** de l'héraldiste Robert Louis (années 1950), pas l'emblème du département |
| Région | 1 blason, 1 logo | le blason est une **composition d'un contributeur** de Wikimédia ; le logo est dans le domaine public (trop simple pour être protégé) mais c'est une **marque déposée** |
| Intercommunalités | aucun | — |

- Aucun blason communal n'est classé « non officiel » sur Commons ; 36 portent l'avertissement générique
  « insignia » de Commons (l'usage de certains emblèmes officiels est restreint dans certains pays).
- L'auteur figure rarement dans les métadonnées lisibles par machine (445 fichiers sur 465) : il est écrit dans la
  description du fichier (champ « artist » du modèle de blason, ou paramètre « author » de la licence). Le prototype
  le lit là.

### L'État

- Le bloc-marque « Marianne » est réservé à l'État : la charte graphique de l'État dit qu'il ne peut être utilisé
  que dans le cadre de ses blocs-marque.

### Les organismes et les entreprises

- Leurs logos sont en général protégés par le droit d'auteur et déposés comme marques. Les montrer à côté de leur nom
  pourrait laisser croire à un partenariat ou à une caution, ce que le service ne peut pas affirmer.

## Règles proposées (appliquées dans le prototype)

1. **Communes** : le blason de Wikidata, seulement si son fichier est dans le domaine public ou sous licence Creative
   Commons BY ou BY-SA, et si son auteur est nommé. Sinon, la maquette du lieu reste.
2. **Crédit** : « Blason : auteur, licence (Wikimedia Commons) », avec un lien vers la page du fichier, dans la fiche
   de l'acteur et au survol de chaque vignette ; une phrase le rappelle sous la règle des acteurs clés.
3. **Servi par le site** : une vignette PNG de 120 pixels de large (environ 13 Ko), rendue par Commons et
   téléchargée une fois ; le navigateur d'un visiteur n'appelle aucun service tiers. Le fichier n'est pas modifié
   (seulement réduit), ce que les licences Creative Commons permettent sans en faire une œuvre dérivée.
4. **Département et région** : ni blason (ceux de Commons ne sont pas leurs emblèmes) ni logo (marques déposées) :
   la maquette de leur siège reste.
5. **L'État et ses services** : jamais le bloc-marque Marianne.
6. **Organismes, entreprises, médias** : aucun logo ; la maquette de leur lieu reste.
7. **Personnes** : inchangé, les initiales, aucune photographie d'élu local.

Résultat de l'acquisition du 20 novembre : 446 blasons retenus (242 dans le domaine public, 178 sous CC BY-SA 4.0,
26 sous CC BY-SA 3.0) ; les autres sont écartés, faute d'auteur nommé ou de licence reconnue. 440 sont publiés : les
6 restants portent un code de commune absent de la géographie en vigueur (anciennes communes). Sur la page d'une
intercommunalité, les communes membres forment une seule carte regroupée, sans blason.

## À décider par T

- Ces règles, et la relecture par un juriste avant une mise en ligne publique.
- Demander aux collectivités l'autorisation de montrer leur logo (une liste de contacts serait à constituer), ou s'en
  tenir aux blasons.
- Signaler à Wikidata les erreurs trouvées en passant (aucune pour la Côte-d'Or ; la vérification a seulement montré
  que le blason du département sur Commons est une proposition).

## Sources consultées

- Sénat, question écrite sur la protection des armoiries communales :
  <https://www.senat.fr/questions/base/2006/qSEQ061024591.html>
- Banque des Territoires, article sur le blason d'une commune :
  <https://www.banquedesterritoires.fr/le-blason-dune-commune-est-tout-le-monde-ou-presque>
- Banque des Territoires, article sur la protection des attributs des collectivités :
  <https://www.banquedesterritoires.fr/les-collectivites-territoriales-et-la-protection-de-leurs-attributs-quelles-possibilites-en-droit>
- Landot avocats, billet du 24 mars 2017 sur l'identité visuelle (logo, blasons) des communes :
  <https://blog.landot-avocats.net/2017/03/24/lidentite-visuelle-logo-blasons-etc-de-la-commune-appartient-elle-a-tous/>
- Charte graphique de l'État, « Le bloc-marque » : <https://www.info.gouv.fr/charte/charte-graphique-les-fondamentaux/le-bloc-marque>
- Wikimedia Commons, pages des fichiers (licence, auteur, catégories), lues par l'API le 20 novembre 2026.

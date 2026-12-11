"""In-memory stand-in for the parts of the Firestore client the app uses."""

import copy
import datetime
import itertools

from google.api_core.exceptions import AlreadyExists, NotFound


class FakeSnapshot:
    def __init__(self, doc_id, data):
        self.id = doc_id
        self._data = data

    @property
    def exists(self):
        return self._data is not None

    def to_dict(self):
        return copy.deepcopy(self._data) if self._data is not None else None


class FakeDocumentReference:
    def __init__(self, db, collection, doc_id):
        self._db = db
        self._collection = collection
        self.id = doc_id

    def get(self):
        self._db._check_reads()
        return FakeSnapshot(self.id, self._db._docs.get(self._collection, {}).get(self.id))

    def set(self, data):
        self._db._docs.setdefault(self._collection, {})[self.id] = copy.deepcopy(data)

    def create(self, data):
        if self.id in self._db._docs.get(self._collection, {}):
            raise AlreadyExists(f"{self._collection}/{self.id} already exists")
        self.set(data)

    def update(self, data):
        existing = self._db._docs.get(self._collection, {}).get(self.id)
        if existing is None:
            raise NotFound(f"{self._collection}/{self.id} not found")
        existing.update(copy.deepcopy(data))


class FakeCollectionReference:
    def __init__(self, db, name):
        self._db = db
        self._name = name

    def document(self, doc_id=None):
        if doc_id is None:
            doc_id = self._db._new_id()
        return FakeDocumentReference(self._db, self._name, doc_id)

    def add(self, data):
        ref = self.document()
        ref.set(data)
        return datetime.datetime.now(datetime.UTC), ref

    def stream(self):
        self._db._check_reads()
        docs = self._db._docs.get(self._name, {})
        return iter([FakeSnapshot(doc_id, copy.deepcopy(data)) for doc_id, data in docs.items()])


class FakeFirestore:
    def __init__(self):
        self._docs = {}
        self._counter = itertools.count(1)
        self._read_error = None

    def collection(self, name):
        return FakeCollectionReference(self, name)

    def fail_reads_with(self, exc):
        """Make every subsequent read raise exc (simulates the database being unavailable)."""
        self._read_error = exc

    def _check_reads(self):
        if self._read_error is not None:
            raise self._read_error

    def _new_id(self):
        return f"auto-id-{next(self._counter)}"

    # Assertion helpers
    def doc(self, collection, doc_id):
        """Return a copy of the stored document, or None if it does not exist."""
        data = self._docs.get(collection, {}).get(doc_id)
        return copy.deepcopy(data) if data is not None else None

    def all_docs(self, collection):
        """Return a list of copies of every document in the collection."""
        return [copy.deepcopy(d) for d in self._docs.get(collection, {}).values()]

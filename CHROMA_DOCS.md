> ## Documentation Index
> Fetch the complete documentation index at: https://docs.trychroma.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Manage Collections

> Learn how to create, get, modify, and delete Chroma collections.

export const Danger = ({title, children}) => <div className="my-6">
    <div className="relative pr-1.5 pb-1.5">
      <div className="absolute top-1.5 left-1.5 right-0 bottom-0 bg-red-500 dark:bg-red-600" />
      <div className="relative border border-black dark:border-gray-500 px-5 py-4 bg-white dark:bg-neutral-900">
        {title && <p className="block mb-2"><strong>{title}</strong></p>}
        {children}
      </div>
    </div>
  </div>;

Chroma lets you manage collections of embeddings, using the **collection** primitive. Collections are the fundamental unit of storage and querying in Chroma.

## Creating Collections

Chroma collections are created with a name. Collection names are used in the url, so there are a few restrictions on them:

* The length of the name must be between 3 and 512 characters.
* The name must start and end with a lowercase letter or a digit, and it can contain dots, dashes, and underscores in between.
* The name must not contain two consecutive dots.
* The name must not be a valid IP address.

<CodeGroup>
  ```python Python theme={null}
  collection = client.create_collection(name="my_collection")
  ```

  ```typescript TypeScript theme={null}
  const collection = await client.createCollection({
    name: "my_collection",
  });
  ```

  ```rust Rust theme={null}
  let collection = client
      .create_collection("my_collection", None, None)
      .await?;
  ```
</CodeGroup>

Note that collection names must be **unique** inside a Chroma database. If you try to create a collection with a name of an existing one, you will see an exception.

### Embedding Functions

When you add documents to a collection, Chroma will embed them for you by using the collection's **embedding function**. Chroma will use [sentence transformer](https://www.sbert.net/index.html) embedding function as a default.

Chroma also offers various embedding function, which you can provide upon creating a collection. For example, you can create a collection using the `OpenAIEmbeddingFunction`:

<Tabs>
  <Tab title="Python" icon="python">
    Install the `openai` package:

    <CodeGroup>
      ```bash pip theme={null}
      pip install openai
      ```

      ```bash poetry theme={null}
      poetry add openai
      ```

      ```bash uv theme={null}
      uv pip install openai
      ```
    </CodeGroup>

    Create your collection with the `OpenAIEmbeddingFunction`:

    ```python theme={null}
    import os
    from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

    collection = client.create_collection(
        name="my_collection",
        embedding_function=OpenAIEmbeddingFunction(
            api_key=os.getenv("OPENAI_API_KEY"),
            model_name="text-embedding-3-small"
        )
    )
    ```

    Instead of having Chroma embed documents, you can also provide embeddings directly when [adding data](./add-data) to a collection. In this case, your collection will not have an embedding function set, and you will be responsible for providing embeddings directly when adding data and querying.

    ```python theme={null}
    collection = client.create_collection(
        name="my_collection",
        embedding_function=None
    )
    ```
  </Tab>

  <Tab title="TypeScript" icon="js">
    Install the `@chroma-core/openai` package to get access to the `OpenAIEmbeddingFunction`:

    <CodeGroup>
      ```bash npm theme={null}
      npm install @chroma-core/openai
      ```

      ```bash pnpm theme={null}
      pnpm add @chroma-core/openai
      ```

      ```bash bun theme={null}
      bun add @chroma-core/openai
      ```

      ```bash yarn theme={null}
      yarn add @chroma-core/openai
      ```
    </CodeGroup>

    Create your collection with the `OpenAIEmbeddingFunction`:

    ```typescript theme={null}
    import { OpenAIEmbeddingFunction } from "@chroma-core/openai";

    const collection = await client.createCollection({
      name: "my_collection",
      embeddingFunction: new OpenAIEmbeddingFunction({
        apiKey: process.env.OPENAI_API_KEY,
        modelName: "text-embedding-3-small",
      }),
    });
    ```

    Instead of having Chroma embed documents, you can also provide embeddings directly when [adding data](./add-data) to a collection. In this case, your collection will not have an embedding function set, and you will be responsible for providing embeddings directly when adding data and querying.

    ```typescript theme={null}
    const collection = await client.createCollection({
      name: "my_collection",
      embeddingFunction: null,
    });
    ```
  </Tab>

  <Tab title="Rust" icon="rust">
    The Rust client expects embeddings to be provided directly when using `add`, `get`, `search` and other functions. Use your provider SDK to generate embeddings, then pass them to Chroma.

    ```rust theme={null}
    collection.add(
        vec!["id1".to_string(), "id2".to_string(), "id3".to_string()],
        vec![
            vec![1.1, 2.3, 3.2],
            vec![4.5, 6.9, 4.4],
            vec![1.1, 2.3, 3.2],
        ],
        Some(vec![
            Some("lorem ipsum...".to_string()),
            Some("doc2".to_string()),
            Some("doc3".to_string()),
        ]),
        None,
        None,
    ).await?;
    ```
  </Tab>
</Tabs>

### Collection Metadata

When creating collections, you can pass the optional `metadata` argument to add a mapping of metadata key-value pairs to your collections. This can be useful for adding general information about the collection like creation time, description of the data stored in the collection, and more.

<CodeGroup>
  ```python Python theme={null}
  from datetime import datetime

  collection = client.create_collection(
      name="my_collection",
      embedding_function=emb_fn,
      metadata={
          "description": "my first Chroma collection",
          "created": str(datetime.now())
      }
  )
  ```

  ```typescript TypeScript theme={null}
  let collection = await client.createCollection({
    name: "my_collection",
    embeddingFunction: emb_fn,
    metadata: {
      description: "my first Chroma collection",
      created: new Date().toString(),
    },
  });
  ```

  ```rust Rust theme={null}
  use chroma::types::Metadata;

  let mut metadata = Metadata::new();
  metadata.insert("description".to_string(), "my first Chroma collection".into());
  metadata.insert("created".to_string(), "2024-01-01T00:00:00Z".into());

  let collection = client
      .create_collection("my_collection", None, Some(metadata))
      .await?;
  ```
</CodeGroup>

## Getting Collections

<Tabs>
  <Tab title="Python" icon="python">
    There are several ways to get a collection after it was created.

    The `get_collection` function will get a collection from Chroma by name. It returns a `Collection` object with `name`, `metadata`, `configuration`, and `embedding_function`.

    ```python theme={null}
    collection = client.get_collection(name="my-collection")
    ```

    The `get_or_create_collection` function behaves similarly, but will create the collection if it doesn't exist. You can pass to it the same arguments `create_collection` expects, and the client will ignore them if the collection already exists.

    ```python theme={null}
    collection = client.get_or_create_collection(
        name="my-collection",
        metadata={"description": "..."}
    )
    ```

    The `list_collections` function returns the collections you have in your Chroma database. The collections will be ordered by creation time from oldest to newest.

    ```python theme={null}
    collections = client.list_collections()
    ```

    By default, `list_collections` returns up to 100 collections. If you have more than 100 collections, or need to get only a subset of your collections, you can use the `limit` and `offset` arguments:

    ```python theme={null}
    first_collections_batch = client.list_collections(limit=100) # get the first 100 collections
    second_collections_batch = client.list_collections(limit=100, offset=100) # get the next 100 collections
    collections_subset = client.list_collections(limit=20, offset=50) # get 20 collections starting from the 50th
    ```

    Current versions of Chroma store the embedding function you used to create a collection on the server, so the client can resolve it for you on subsequent "get" operations. If you are running an older version of the Chroma client or server (earlier than 1.1.13), you will need to provide the same embedding function you used to create a collection when using `get_collection`:

    ```python theme={null}
    collection = client.get_collection(
        name='my-collection',
        embedding_function=ef
    )
    ```
  </Tab>

  <Tab title="TypeScript" icon="js">
    There are several ways to get a collection after it was created.

    The `getCollection` function will get a collection from Chroma by name. It returns a collection object with `name`, `metadata`, `configuration`, and `embeddingFunction`. If you did not provide an embedding function to `createCollection`, you can provide it to `getCollection`.

    ```typescript theme={null}
    const collection = await client.getCollection({ name: "my-collection " });
    ```

    The `getOrCreate` function behaves similarly, but will create the collection if it doesn't exist. You can pass to it the same arguments `createCollection` expects, and the client will ignore them if the collection already exists.

    ```typescript theme={null}
    const collection = await client.getOrCreateCollection({
      name: "my-collection",
      metadata: { description: "..." },
    });
    ```

    If you need to get multiple collections at once, you can use `getCollections()`:

    ```typescript theme={null}
    const [col1, col2] = client.getCollections(["col1", "col2"]);
    ```

    The `listCollections` function returns all the collections you have in your Chroma database. The collections will be ordered by creation time from oldest to newest.

    ```typescript theme={null}
    const collections = await client.listCollections();
    ```

    By default, `listCollections` returns up to 100 collections. If you have more than 100 collections, or need to get only a subset of your collections, you can use the `limit` and `offset` arguments:

    ```typescript theme={null}
    const firstCollectionsBatch = await client.listCollections({ limit: 100 }); // get the first 100 collections
    const secondCollectionsBatch = await client.listCollections({
      limit: 100,
      offset: 100,
    }); // get the next 100 collections
    const collectionsSubset = await client.listCollections({
      limit: 20,
      offset: 50,
    }); // get 20 collections starting from the 50th
    ```

    Current versions of Chroma store the embedding function you used to create a collection on the server, so the client can resolve it for you on subsequent "get" operations. If you are running an older version of the Chroma JS/TS client (earlier than 3.04) or server (earlier than 1.1.13), you will need to provide the same embedding function you used to create a collection when using `getCollection` and `getCollections`:

    ```typescript theme={null}
    const collection = await client.getCollection({
      name: "my-collection",
      embeddingFunction: ef,
    });

    const [col1, col2] = client.getCollections([
      { name: "col1", embeddingFunction: openaiEF },
      { name: "col2", embeddingFunction: defaultEF },
    ]);
    ```
  </Tab>

  <Tab title="Rust" icon="rust">
    Use the client to get collections or list them with pagination.

    ```rust theme={null}
    let collection = client.get_collection("my-collection").await?;

    let collection = client
        .get_or_create_collection("my-collection", None, None)
        .await?;

    let collections = client.list_collections(100, Some(0)).await?;
    ```
  </Tab>
</Tabs>

## Modifying Collections

After a collection is created, you can modify its name, metadata and elements of its [index configuration](./configure) with the `modify` method:

<CodeGroup>
  ```python Python theme={null}
  collection.modify(
     name="new-name",
     metadata={"description": "new description"}
  )
  ```

  ```typescript TypeScript theme={null}
  await collection.modify({
    name: "new-name",
    metadata: { description: "new description" },
  });
  ```
</CodeGroup>

## Deleting Collections

You can delete a collection by name. This action will delete a collection, all of its embeddings, and associated documents and records' metadata.

<Danger>
  Deleting collections is destructive and not reversible
</Danger>

<CodeGroup>
  ```python Python theme={null}
  client.delete_collection(name="my-collection")
  ```

  ```typescript TypeScript theme={null}
  await client.deleteCollection({ name: "my-collection" });
  ```
</CodeGroup>

## Convenience Methods

Collections also offer a few useful convenience methods:

* `count` - returns the number of records in the collection.
* `peek` - returns the first 10 records in the collection.

<CodeGroup>
  ```python Python theme={null}
  collection.count()
  collection.peek()
  ```

  ```typescript TypeScript theme={null}
  await collection.count();
  await collection.peek();
  ```
</CodeGroup>

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.trychroma.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Adding Data to Chroma Collections

> Learn how to add data to Chroma collections.

## Adding Data

Use `.add` to insert new records into a collection. Each record needs a unique string `id`.

<CodeGroup>
  ```python Python theme={null}
  collection.add(
      ids=["id1", "id2", "id3"],
      documents=["lorem ipsum...", "doc2", "doc3"],
      metadatas=[{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  )
  ```

  ```typescript TypeScript theme={null}
  await collection.add({
      ids: ["id1", "id2", "id3"],
      documents: ["lorem ipsum...", "doc2", "doc3"],
      metadatas: [{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  });
  ```

  ```rust Rust theme={null}
  // pub async fn add(
  //       &self,
  //       ids: Vec<String>,
  //       embeddings: Vec<Vec<f32>>,
  //       documents: Option<Vec<Option<String>>>,
  //       uris: Option<Vec<Option<String>>>,
  //       metadatas: Option<Vec<Option<Metadata>>>,
  //  ) -> Result<AddCollectionRecordsResponse, ChromaHttpClientError>
  collection.add(
      vec!["id1".to_string(), "id2".to_string(), "id3".to_string()],
      vec![
          vec![1.1, 2.3, 3.2],
          vec![4.5, 6.9, 4.4],
          vec![1.1, 2.3, 3.2],
      ],
      Some(vec![
          Some("lorem ipsum...".to_string()),
          Some("doc2".to_string()),
          Some("doc3".to_string()),
      ]),
      None,
      None,
  ).await?;
  ```
</CodeGroup>

You must provide either `documents`, `embeddings`, or both. `metadatas` are always optional.
When only providing `documents`, Chroma will generate embeddings for you using the collection's [embedding function](/docs/embeddings/embedding-functions).

If you've already computed embeddings, pass them alongside `documents`. Chroma will store both as-is without re-embedding the documents.

<CodeGroup>
  ```python Python theme={null}
  collection.add(
      ids=["id1", "id2", "id3"],
      embeddings=[[1.1, 2.3, 3.2], [4.5, 6.9, 4.4], [1.1, 2.3, 3.2]],
      documents=["doc1", "doc2", "doc3"],
      metadatas=[{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  )
  ```

  ```typescript TypeScript theme={null}
  await collection.add({
      ids: ["id1", "id2", "id3"],
      embeddings: [[1.1, 2.3, 3.2], [4.5, 6.9, 4.4], [1.1, 2.3, 3.2]],
      documents: ["doc1", "doc2", "doc3"],
      metadatas: [{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  })
  ```

  ```rust Rust theme={null}
  collection.add(
      vec!["id1".to_string(), "id2".to_string(), "id3".to_string()],
      vec![
          vec![1.1, 2.3, 3.2],
          vec![4.5, 6.9, 4.4],
          vec![1.1, 2.3, 3.2],
      ],
      Some(vec![
          Some("lorem ipsum...".to_string()),
          Some("doc2".to_string()),
          Some("doc3".to_string()),
      ]),
      None,
      None,
  ).await?;
  ```
</CodeGroup>

If your documents are stored elsewhere, you can add just embeddings and metadata. Use the `ids` to associate records with your external documents.
This is a useful pattern if your documents are very large, such as high-resolution
images or videos.

<CodeGroup>
  ```python Python theme={null}
  collection.add(
      ids=["id1", "id2", "id3"],
      embeddings=[[1.1, 2.3, 3.2], [4.5, 6.9, 4.4], [1.1, 2.3, 3.2]],
      metadatas=[{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  )
  ```

  ```typescript TypeScript theme={null}
  await collection.add({
      ids: ["id1", "id2", "id3"],
      embeddings: [[1.1, 2.3, 3.2], [4.5, 6.9, 4.4], [1.1, 2.3, 3.2]],
      metadatas: [{"chapter": 3, "verse": 16}, {"chapter": 3, "verse": 5}, {"chapter": 29, "verse": 11}],
  })
  ```

  ```rust Rust theme={null}
  collection.add(
      vec!["id1".to_string(), "id2".to_string(), "id3".to_string()],
      vec![
          vec![1.1, 2.3, 3.2],
          vec![4.5, 6.9, 4.4],
          vec![1.1, 2.3, 3.2],
      ],
      None,
      None,
      None,
  ).await?;
  ```
</CodeGroup>

## Metadata

Metadata values can be strings, integers, floats, or booleans. Additionally, you can store arrays of these types.

<CodeGroup>
  ```python Python theme={null}
  collection.add(
      ids=["id1"],
      documents=["lorem ipsum..."],
      metadatas=[{
          "chapter": 3,
          "tags": ["fiction", "adventure"],
          "scores": [1, 2, 3],
      }],
  )
  ```

  ```typescript TypeScript theme={null}
  await collection.add({
      ids: ["id1"],
      documents: ["lorem ipsum..."],
      metadatas: [{
          chapter: 3,
          tags: ["fiction", "adventure"],
          scores: [1, 2, 3],
      }],
  });
  ```

  ```rust Rust theme={null}
  use chroma::types::{Metadata, MetadataValue};

  let mut metadata = Metadata::new();
  metadata.insert("chapter".into(), MetadataValue::Int(3));
  metadata.insert(
      "tags".into(),
      MetadataValue::StringArray(vec!["fiction".to_string(), "adventure".to_string()]),
  );
  metadata.insert("scores".into(), MetadataValue::IntArray(vec![1, 2, 3]));
  ```
</CodeGroup>

All elements in an array must be the same type, and empty arrays are not allowed. You can filter on array metadata using the `$contains` and `$not_contains` operators — see [Metadata Filtering](/docs/querying-collections/metadata-filtering#using-array-metadata) for details.

## Behaviors

* If you add a record with an ID that already exists in the collection, it will be ignored without throwing an error. In order to overwrite data in your collection, you must [update](./update-data) the data.
* If the supplied embeddings don't match the dimensionality of embeddings already in the collection, an exception will be raised.

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.trychroma.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Query and Get

> Learn how to query and retrieve data from Chroma collections.

export const Callout = ({title, children}) => <div className="my-6">
    <div className="relative pr-1.5 pb-1.5">
      <div className="absolute top-1.5 left-1.5 right-0 bottom-0 bg-blue-500 dark:bg-blue-600" />
      <div className="relative border border-black dark:border-gray-500 px-5 py-4 bg-white dark:bg-neutral-900">
        {title && <p className="block mb-2"><strong>{title}</strong></p>}
        {children}
      </div>
    </div>
  </div>;

<Callout title="New Search API Available">
  Dense vector search, hybrid search, and more are available in the new powerful [Search API](/cloud/search-api/overview) for Chroma Cloud databases.
</Callout>

The Query API enables nearest-neighbor similarity search over dense embeddings.
Use the Get API when you want to retrieve records without similarity ranking.

<Tabs>
  <Tab title="Python" icon="python">
    ## Query

    You can query a collection to run a similarity search using `.query`:

    ```python theme={null}
    collection.query(
        query_texts=["thus spake zarathustra", "the oracle speaks"]
    )
    ```

    Chroma will use the collection's [embedding function](../embeddings/embedding-functions) to embed your text queries, and use the output to run a vector similarity search against your collection.

    Instead of providing `query_texts`, you can provide `query_embeddings` directly. You will be required to do so if your collection does not have an embedding function attached to it. The dimension of your query embedding must match the dimension of the embeddings in your collection.

    Python also supports `query_images` and `query_uris` as query inputs.

    ```python theme={null}
    collection.query(
        query_embeddings=[[11.1, 12.1, 13.1], [1.1, 2.3, 3.2]]
    )
    ```

    By default, Chroma will return 10 results per input query. You can modify this number using the `n_results` argument:

    ```python theme={null}
    collection.query(
        query_embeddings=[[11.1, 12.1, 13.1], [1.1, 2.3, 3.2]],
        n_results=100
    )
    ```

    The `ids` argument lets you constrain the search only to records with the IDs from the provided list:

    ```python theme={null}
    collection.query(
        query_embeddings=[[11.1, 12.1, 13.1], [1.1, 2.3, 3.2]],
        n_results=100,
        ids=["id1", "id2"]
    )
    ```

    Both `query` and `get` support `where` for [metadata filtering](./metadata-filtering) and `where_document` for [full-text search and regex](./full-text-search):

    ```python theme={null}
    collection.query(
        query_embeddings=[[11.1, 12.1, 13.1], [1.1, 2.3, 3.2]],
        n_results=100,
        where={"page": 10}, # query records with metadata field 'page' equal to 10
        where_document={"$contains": "search string"} # query records with the search string in the records' document
    )
    ```

    ## Get

    Use `.get` to retrieve records by ID and/or filters without similarity ranking:

    ```python theme={null}
    collection.get(ids=["id1", "id2"]) # by IDs

    collection.get(limit=100, offset=0) # with pagination
    ```
  </Tab>

  <Tab title="TypeScript" icon="js">
    ## Query

    You can query a collection to run a similarity search using `.query`:

    ```typescript theme={null}
    await collection.query({
      queryTexts: ["thus spake zarathustra", "the oracle speaks"],
    });
    ```

    Chroma will use the collection's [embedding function](../embeddings/embedding-functions) to embed your text queries, and use the output to run a vector similarity search against your collection.

    Instead of providing `queryTexts`, you can provide `queryEmbeddings` directly. You will be required to do so if your collection does not have an embedding function attached to it. The dimension of your query embedding must match the dimension of the embeddings in your collection.

    ```typescript theme={null}
    await collection.query({
      queryEmbeddings: [
        [11.1, 12.1, 13.1],
        [1.1, 2.3, 3.2],
      ],
    });
    ```

    By default, Chroma will return 10 results per input query. You can modify this number using the `nResults` argument:

    ```typescript theme={null}
    await collection.query({
      queryEmbeddings: [
        [11.1, 12.1, 13.1],
        [1.1, 2.3, 3.2],
      ],
      nResults: 100,
    });
    ```

    The `ids` argument lets you constrain the search only to records with the IDs from the provided list:

    ```typescript theme={null}
    await collection.query({
      queryEmbeddings: [
        [11.1, 12.1, 13.1],
        [1.1, 2.3, 3.2],
      ],
      nResults: 100,
      ids: ["id1", "id2"],
    });
    ```

    Both `query` and `get` support `where` for [metadata filtering](./metadata-filtering) and `whereDocument` for [full-text search and regex](./full-text-search):

    ```typescript theme={null}
    await collection.query({
      queryEmbeddings: [
        [11.1, 12.1, 13.1],
        [1.1, 2.3, 3.2],
      ],
      nResults: 5,
      where: { page: 10 }, // metadata field 'page' equal to 10
      whereDocument: { $contains: "search string" }, // documents containing "search string"
    });
    ```

    ## Get

    Use `.get` to retrieve records by ID and/or filters without similarity ranking:

    ```typescript theme={null}
    await collection.get({ ids: ["id1", "id2"] }); // By IDs

    await collection.get({ limit: 100, offset: 0 }); // With pagination
    ```

    ## Type inference

    You can also pass type arguments to `.get` and `.query` for the shape of your metadata. This gives you type inference for your metadata objects:

    ```typescript theme={null}
    const results = await collection.get<{page: number; title: string}>({
      ids: ["id1", "id2"],
    });

    const rows = results.rows();
    rows.forEach((row) => {
      console.log(row.id, row.metadata?.page);
    });
    ```
  </Tab>

  <Tab title="Rust" icon="rust">
    ## Query

    You can query a collection to run a similarity search using `.query`:

    ```rust theme={null}
    use chroma_types::IncludeList;

    // pub async fn query(
    //    &self,
    //    query_embeddings: Vec<Vec<f32>>,
    //    n_results: Option<u32>,
    //    where: Option<Where>,
    //    ids: Option<Vec<String>>,
    //    include: Option<IncludeList>,
    // ) -> Result<QueryResponse, ChromaHttpClientError>

    let results = collection
        .query(
            vec![vec![11.1, 12.1, 13.1], vec![1.1, 2.3, 3.2]],
            None,
            None,
            None,
            None,
        )
        .await?;
    ```

    Embeddings must be provided directly to the Rust client.

    By default, Chroma returns 10 results per input query. You can modify this number using `n_results`:

    ```rust theme={null}
    let results = collection
        .query(
            vec![vec![11.1, 12.1, 13.1], vec![1.1, 2.3, 3.2]],
            Some(100), // n_results
            None,
            None,
            None,
        )
        .await?;
    ```

    The `ids` argument lets you constrain the search only to records with the IDs from the provided list:

    ```rust theme={null}
    let results = collection
        .query(
            vec![vec![11.1, 12.1, 13.1], vec![1.1, 2.3, 3.2]],
            Some(5),
            None,
            Some(vec!["id1".to_string(), "id2".to_string()]), // ids
            None,
        )
        .await?;
    ```

    ## Get

    Use `.get` to retrieve records by ID and/or filters without similarity ranking:

    ```rust theme={null}
    let response = collection
        .get(
            Some(vec!["id1".to_string(), "id2".to_string()]),
            None,
            Some(10),
            Some(0),
            Some(IncludeList::default_get()),
        )
        .await?;
    ```
  </Tab>
</Tabs>

## Results Shape

Chroma returns `.query` and `.get` results in **column-major** form (arrays per field). `.query` results are grouped per input query; `.get` results are a flat list of records.

<CodeGroup>
  ```python Python theme={null}
  class QueryResult(TypedDict):
      ids: List[IDs]
      embeddings: Optional[List[Embeddings]]
      documents: Optional[List[List[Document]]]
      uris: Optional[List[List[URI]]]
      metadatas: Optional[List[List[Metadata]]]
      distances: Optional[List[List[float]]]
      included: Include

  class GetResult(TypedDict):
      ids: List[ID]
      embeddings: Optional[Embeddings]
      documents: Optional[List[Document]]
      uris: Optional[URIs]
      metadatas: Optional[List[Metadata]]
      included: Include
  ```

  ```typescript TypeScript theme={null}
  class QueryResult {
    public readonly ids: string[][];
    public readonly distances: (number | null)[][];
    public readonly documents: (string | null)[][];
    public readonly embeddings: (number[] | null)[][];
    public readonly metadatas: (Record<string, string | number | boolean> | null)[][];
    public readonly uris: (string | null)[][];
    public readonly include: Include[];
  }

  class GetResult {
    public readonly ids: string[];
    public readonly documents: (string | null)[];
    public readonly embeddings: number[][];
    public readonly metadatas: (Record<string, string | number | boolean> | null)[];
    public readonly uris: (string | null)[];
    public readonly include: Include[];
  }
  ```

  ```rust Rust theme={null}
  pub struct QueryResponse {
      pub ids: Vec<Vec<String>>,
      pub embeddings: Option<Vec<Vec<Option<Vec<f32>>>>>,
      pub documents: Option<Vec<Vec<Option<String>>>>,
      pub uris: Option<Vec<Vec<Option<String>>>>,
      pub metadatas: Option<Vec<Vec<Option<HashMap<String, MetadataValue>>>>>,
      pub distances: Option<Vec<Vec<Option<f32>>>>,
      pub include: Vec<Include>,
  }

  pub struct GetResponse {
      pub ids: Vec<String>,
      pub embeddings: Option<Vec<Vec<f32>>>,
      pub documents: Option<Vec<Option<String>>>,
      pub uris: Option<Vec<Option<String>>>,
      pub metadatas: Option<Vec<Option<HashMap<String, MetadataValue>>>>,
      pub include: Vec<Include>,
  }
  ```
</CodeGroup>

Here is a concrete example of what these responses look like in practice:

```json theme={null}
// Query result
{
  "ids": [["doc_1", "doc_7"]],
  "embeddings": [[[1, 2, 3, 4], [1, 2, 3, 4]]],
  "documents": [["Chroma stores vectors.", "Embeddings power semantic search."]],
  "metadatas": [[
    {"source": "docs", "topic": "intro"},
    {"source": "blog", "topic": "search"}
  ]],
  "distances": [[0.12, 0.21]],
  "included": ["embeddings", "documents", "metadatas", "distances"]
}
// Get result
{
  "ids": ["doc_1", "doc_7"],
  "embeddings": [[1, 2, 3, 4], [1, 2, 3, 4]],
  "documents": ["Chroma stores vectors.", "Embeddings power semantic search."],
  "metadatas": [
    {"source": "docs", "topic": "intro"},
    {"source": "blog", "topic": "search"}
  ],
  "included": ["documents", "metadatas"]
}
```

In the results from the Get operation, corresponding elements in each array belong
to the same document.

<CodeGroup>
  ```python Python theme={null}
  result = collection.get(include=["documents", "metadatas"])
  for id, document, metadata in zip(result["ids"], result["documents"], result["metadatas"]):
      print(id, document, metadata)
  ```

  ```typescript TypeScript theme={null}
  const result = await collection.get();

  const first_document = {
      id: result["ids"][0],
      document: result["documents"][0],
      metadatas: result["metadatas"][0]
  }

  // Use the .rows() function for easy iteration
  for (const row of result.rows()) {
    console.log(row.id, row.document, row.metadata);
  }
  ```

  ```rust Rust theme={null}
  let result = collection.get(None, None, None, None, None).await?;
  if let (Some(documents), Some(metadatas)) = (&result.documents, &result.metadatas) {
      for i in 0..result.ids.len() {
          let id = &result.ids[i];
          let document = &documents[i];
          let metadata = &metadatas[i];
          println!("{id:?} {document:?} {metadata:?}");
      }
  }
  ```
</CodeGroup>

Query is a batch API and returns results grouped per input. A common pattern is to iterate over each query's “batch” of results, then iterate within that batch.

<CodeGroup>
  ```python Python theme={null}
  result = collection.query(query_texts=["first query", "second query"])
  for ids, documents, metadatas in zip(result["ids"], result["documents"], result["metadatas"]):
      for id, document, metadata in zip(ids, documents, metadatas):
          print(id, document, metadata)
  ```

  ```typescript TypeScript theme={null}
  const result = await collection.query({ queryTexts: ["first query", "second query"] });
  for (const batch of result.rows()) {
    for (const row of batch) {
      console.log(row.id, row.document, row.metadata, row.distance);
    }
  }
  ```

  ```rust Rust theme={null}
  let result = collection
      .query(vec![vec![0.1, 0.2, 0.3]], None, None, None, None)
      .await?;

  if let (Some(doc_batches), Some(meta_batches)) = (&result.documents, &result.metadatas) {
      for batch_i in 0..result.ids.len() {
          let ids = &result.ids[batch_i];
          let documents = &doc_batches[batch_i];
          let metadatas = &meta_batches[batch_i];
          for j in 0..ids.len() {
              let id = &ids[j];
              let document = &documents[j];
              let metadata = &metadatas[j];
              println!("{id:?} {document:?} {metadata:?}");
          }
      }
  }
  ```
</CodeGroup>

## Choosing Which Data is Returned

By default, Query returns `documents`, `metadatas`, and `distances`, and Get returns `documents` and `metadatas`.

Use `include` to control what comes back. `ids` are always returned.

<CodeGroup>
  ```python Python theme={null}
  collection.query(
      query_texts=["my query"],
      include=["documents", "metadatas", "embeddings"],
  )

  collection.get(include=["documents"])
  ```

  ```typescript TypeScript theme={null}
  await collection.query({
    queryTexts: ["my query"],
    include: ["documents", "metadatas", "embeddings"],
  });

  await collection.get({ include: ["documents"] });
  ```

  ```rust Rust theme={null}
  use chroma_types::{Include, IncludeList};

  let include = IncludeList(vec![Include::Document, Include::Metadata]);

  let results = collection
      .query(vec![vec![0.1, 0.2, 0.3]], Some(5), None, None, Some(include))
      .await?;
  ```
</CodeGroup>

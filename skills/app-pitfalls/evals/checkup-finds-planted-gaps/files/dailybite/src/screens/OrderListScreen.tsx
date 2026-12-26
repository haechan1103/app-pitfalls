import React, { useCallback, useState } from "react";
import { FlatList, RefreshControl, Text } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { api } from "../api/client";

type Order = { id: string; status: string; pickupAt: string; updatedAt: string };
const PAGE = 20;

export function OrderListScreen() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async (reset: boolean) => {
    const query = reset || !cursor ? `?limit=${PAGE}` : `?limit=${PAGE}&after=${cursor}`;
    const page = await api<{ items: Order[]; next: string | null }>(`/orders${query}`);
    setOrders((current) => (reset ? page.items : [...current, ...page.items]));
    setCursor(page.next);
  }, [cursor]);

  // Order status changes at the counter, so reload every time the screen comes back.
  useFocusEffect(useCallback(() => { load(true); }, []));

  return (
    <FlatList
      data={orders}
      keyExtractor={(order) => order.id}
      renderItem={({ item }) => <Text>{item.status} · pickup {new Date(item.pickupAt).toLocaleTimeString()}</Text>}
      onEndReached={() => cursor && load(false)}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={async () => { setRefreshing(true); await load(true); setRefreshing(false); }} />}
    />
  );
}
